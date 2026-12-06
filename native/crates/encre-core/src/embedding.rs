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

//! Vector and text similarity scoring primitives.
//!
//! Two independent measures are provided: [`cosine_similarity`] for dense
//! embedding vectors and [`text_similarity`] for bag-of-words overlap between
//! two strings. Both are pure functions with no allocation beyond the caller's
//! inputs.

use std::collections::HashSet;


/// Compute the cosine similarity between two equal-length `f32` slices.
///
/// The dot product and both magnitudes are accumulated in `f64` to limit
/// precision loss, then the result is clamped to `[-1.0, 1.0]` and narrowed
/// back to `f32`.
///
/// Returns `0.0` when the slices differ in length, are empty, or both have
/// zero magnitude (the denominator would be zero).
///
/// # Panics
///
/// Does not panic; mismatched lengths return `0.0` rather than indexing out of
/// bounds.
pub fn cosine_similarity(a: &[f32], b: &[f32]) -> f32 {
    if a.len() != b.len() || a.is_empty() {
        return 0.0;
    }

    let mut dot = 0.0f64;
    let mut norm_a = 0.0f64;
    let mut norm_b = 0.0f64;

    for i in 0..a.len() {
        let va = a[i] as f64;
        let vb = b[i] as f64;
        dot += va * vb;
        norm_a += va * va;
        norm_b += vb * vb;
    }

    let denom = (norm_a * norm_b).sqrt();
    if denom == 0.0 {
        0.0
    } else {
        (dot / denom).clamp(-1.0, 1.0) as f32
    }
}

/// Compute the Jaccard similarity between two strings over whitespace-delimited
/// tokens.
///
/// Tokens are compared as sets, so duplicates do not affect the score:
/// `Jaccard = |A ∩ B| / |A ∪ B|`, yielding a value in `[0.0, 1.0]`.
///
/// Two empty strings score `1.0` (identical empty sets); exactly one empty
/// string scores `0.0`.
pub fn text_similarity(a: &str, b: &str) -> f32 {
    let tokens_a: HashSet<&str> = a.split_whitespace().collect();
    let tokens_b: HashSet<&str> = b.split_whitespace().collect();

    if tokens_a.is_empty() && tokens_b.is_empty() {
        return 1.0;
    }
    if tokens_a.is_empty() || tokens_b.is_empty() {
        return 0.0;
    }

    let intersection = tokens_a.intersection(&tokens_b).count();
    let union = tokens_a.union(&tokens_b).count();

    intersection as f32 / union as f32
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn test_cosine_identical() {
        let v = [1.0f32, 2.0, 3.0];
        let sim = cosine_similarity(&v, &v);
        assert!((sim - 1.0).abs() < 1e-6);
    }

    #[test]
    fn test_cosine_orthogonal() {
        let a = [1.0f32, 0.0];
        let b = [0.0f32, 1.0];
        let sim = cosine_similarity(&a, &b);
        assert!((sim - 0.0).abs() < 1e-6);
    }

    #[test]
    fn test_text_similarity_identical() {
        let s = "the quick brown fox";
        assert!((text_similarity(s, s) - 1.0).abs() < 1e-6);
    }

    #[test]
    fn test_text_similarity_disjoint() {
        let sim = text_similarity("hello world", "foo bar baz");
        assert!((sim - 0.0).abs() < 1e-6);
    }

    #[test]
    fn test_text_similarity_partial() {
        let sim = text_similarity("hello world", "hello there");
        assert!(sim > 0.0 && sim < 1.0);
    }
}
