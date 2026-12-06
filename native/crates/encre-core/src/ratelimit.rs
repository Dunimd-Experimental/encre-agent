//! Copyright © 2025-2026 Wenze Wei. All Rights Reserved.
//!
//! This file is part of Encre Agent.
//! The Encre Agent project belongs to the Dunimd Team.
//!
//! Licensed under the Apache License, Version 2.0 (the "License");
//! You may not use this file except in compliance with the License.
//! You may obtain a copy of the License at
//!
//!     http://www.apache.org/licenses/LICENSE-2.0
//!
//! Unless required by applicable law or agreed to in writing, software
//! distributed under the License is distributed on an "AS IS" BASIS,
//! WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
//! See the License for the specific language governing permissions and
//! limitations under the License.
//!
//! DISCLAIMER: Users must comply with applicable AI regulations.
//! Non-compliance may result in service termination or legal liability.

//! Sliding-window rate limiter — the single authority for tool-call budgets.
//!
//! Each limiter instance is identified by a caller-supplied scope string and
//! tracks one rolling window per tool.  Three nested budgets (per minute,
//! per hour, per day) are evaluated cheapest-first; the first exhausted
//! budget returns a refusal with the exact retry-after delay plus the number
//! of calls left in the daily budget.  Concurrency slots are counted here as
//! well so the harness can gate parallel tool execution without keeping a
//! second copy of the state in Python.

use std::collections::HashMap;
use std::sync::{Mutex, MutexGuard, OnceLock};
use std::time::{SystemTime, UNIX_EPOCH};

const MINUTE: f64 = 60.0;
const HOUR: f64 = 3_600.0;
const DAY: f64 = 86_400.0;

#[derive(Default)]
struct LimiterState {
    windows: HashMap<String, Vec<f64>>,
    concurrent: i64,
}

fn limiters() -> &'static Mutex<HashMap<String, LimiterState>> {
    static LIMITERS: OnceLock<Mutex<HashMap<String, LimiterState>>> = OnceLock::new();
    LIMITERS.get_or_init(|| Mutex::new(HashMap::new()))
}

fn limiters_lock() -> MutexGuard<'static, HashMap<String, LimiterState>> {
    limiters()
        .lock()
        .unwrap_or_else(|poisoned| poisoned.into_inner())
}

fn now_secs() -> f64 {
    SystemTime::now()
        .duration_since(UNIX_EPOCH)
        .map(|elapsed| elapsed.as_secs_f64())
        .unwrap_or(0.0)
}

/// Record one call to *tool* and report whether it is within budget.
///
/// Returns ``(allowed, retry_after_seconds, remaining_today)``.  A refused
/// call is not counted, so the caller can retry once the delay elapses.
pub fn check(
    scope: &str,
    tool: &str,
    per_minute: u32,
    per_hour: u32,
    per_day: u32,
) -> (bool, f64, i64) {
    let now = now_secs();
    let mut guard = limiters_lock();
    let state = guard.entry(scope.to_string()).or_default();
    let window = state.windows.entry(tool.to_string()).or_default();
    window.retain(|stamp| now - *stamp < DAY);

    let minute_hits = window
        .iter()
        .filter(|stamp| now - **stamp < MINUTE)
        .count() as u32;
    if minute_hits >= per_minute {
        let oldest = window.first().copied().unwrap_or(now);
        let delay = MINUTE - (now - oldest) + 0.1;
        return (false, delay.max(0.0), 0);
    }

    let hour_hits = window
        .iter()
        .filter(|stamp| now - **stamp < HOUR)
        .count() as u32;
    if hour_hits >= per_hour {
        let oldest = window.first().copied().unwrap_or(now);
        let delay = HOUR - (now - oldest) + 0.1;
        return (false, delay.max(0.0), 0);
    }

    let day_hits = window.len() as u32;
    if day_hits >= per_day {
        let oldest = window.first().copied().unwrap_or(now);
        let delay = DAY - (now - oldest) + 0.1;
        return (false, delay.max(0.0), 0);
    }

    window.push(now);
    let remaining = i64::from(per_day.saturating_sub(day_hits + 1));
    (true, 0.0, remaining)
}

/// Forget every window and concurrency counter for *scope*.
pub fn reset(scope: &str) {
    limiters_lock().remove(scope);
}

/// Tool names that recorded at least one call in the last day, sorted.
pub fn active_tools(scope: &str) -> Vec<String> {
    let now = now_secs();
    let mut guard = limiters_lock();
    let mut out: Vec<String> = Vec::new();
    if let Some(state) = guard.get_mut(scope) {
        for (name, window) in state.windows.iter_mut() {
            window.retain(|stamp| now - *stamp < DAY);
            if !window.is_empty() {
                out.push(name.clone());
            }
        }
    }
    out.sort();
    out
}

/// Take a concurrency slot when fewer than *max_concurrent* are in use.
pub fn try_acquire_slot(scope: &str, max_concurrent: u32) -> bool {
    let mut guard = limiters_lock();
    let state = guard.entry(scope.to_string()).or_default();
    if state.concurrent >= i64::from(max_concurrent) {
        return false;
    }
    state.concurrent += 1;
    true
}

/// Release one concurrency slot; a release without a matching acquire is
/// clamped at zero.
pub fn release_slot(scope: &str) {
    let mut guard = limiters_lock();
    if let Some(state) = guard.get_mut(scope) {
        state.concurrent = (state.concurrent - 1).max(0);
    }
}

/// Exponential retry delay for *attempts*, capped at 60 seconds, with a
/// sub-second jitter so parallel callers do not retry in lockstep.
pub fn backoff(attempts: u32) -> f64 {
    let base = 2f64.powi(attempts.min(16) as i32).min(60.0);
    let nanos = SystemTime::now()
        .duration_since(UNIX_EPOCH)
        .map(|elapsed| elapsed.subsec_nanos())
        .unwrap_or(0);
    let jitter = f64::from(nanos % 500_000) / 1_000_000.0;
    base + jitter
}
