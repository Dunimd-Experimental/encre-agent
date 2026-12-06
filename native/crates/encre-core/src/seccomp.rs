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

//! Linux seccomp deny-list for the unified sandbox policy.
//!
//! The BPF program is built in the parent process ([`build_plan`]) and only
//! installed in the child's ``pre_exec`` hook ([`apply`]), so no allocation
//! happens after ``fork``.  Every dangerous syscall in the list returns
//! ``EPERM``; a mismatched architecture kills the process outright.
//!
//! The list mirrors the kernel-surface controls Docker gets from its default
//! seccomp profile: mount / ptrace / BPF / kexec / kernel modules / keyrings /
//! reboot / swap / hostname / namespace escape / cross-process memory access.

#[cfg(target_os = "linux")]
mod linux_impl {
    use std::os::raw::{c_uint, c_void};

    const PR_SET_SECCOMP: libc::c_int = 22;
    const SECCOMP_MODE_FILTER: libc::c_ulong = 2;

    const SECCOMP_RET_KILL_PROCESS: c_uint = 0x8000_0000;
    const SECCOMP_RET_ALLOW: c_uint = 0x7fff_0000;
    const SECCOMP_RET_ERRNO: c_uint = 0x0005_0000;
    const SECCOMP_RET_DATA: c_uint = 0x0000_ffff;

    const BPF_LD: u16 = 0x00;
    const BPF_W: u16 = 0x00;
    const BPF_ABS: u16 = 0x20;
    const BPF_JMP: u16 = 0x05;
    const BPF_JEQ: u16 = 0x10;
    const BPF_K: u16 = 0x00;
    const BPF_RET: u16 = 0x06;

    /// Offset of ``seccomp_data.nr`` (first 32-bit field).
    const OFFSET_NR: u32 = 0;
    /// Offset of ``seccomp_data.arch`` (second 32-bit field).
    const OFFSET_ARCH: u32 = 4;

    #[cfg(target_arch = "x86_64")]
    const AUDIT_ARCH_CURRENT: u32 = 0xC000_003E;
    #[cfg(target_arch = "aarch64")]
    const AUDIT_ARCH_CURRENT: u32 = 0xC000_00B7;

    /// A ready-to-install BPF program.
    pub struct SeccompPlan {
        filter: Vec<libc::sock_filter>,
    }

    fn stmt(code: u16, k: u32) -> libc::sock_filter {
        libc::sock_filter {
            code,
            jt: 0,
            jf: 0,
            k,
        }
    }

    fn jump(code: u16, k: u32, jt: u8, jf: u8) -> libc::sock_filter {
        libc::sock_filter { code, jt, jf, k }
    }

    /// Syscall numbers denied with ``EPERM``.
    ///
    /// The numbers come from ``libc`` so both x86_64 and aarch64 stay correct.
    fn denied_syscalls() -> Vec<libc::c_long> {
        vec![
            libc::SYS_mount,
            libc::SYS_umount2,
            libc::SYS_ptrace,
            libc::SYS_bpf,
            libc::SYS_perf_event_open,
            libc::SYS_kexec_load,
            libc::SYS_init_module,
            libc::SYS_finit_module,
            libc::SYS_delete_module,
            libc::SYS_keyctl,
            libc::SYS_add_key,
            libc::SYS_request_key,
            libc::SYS_reboot,
            libc::SYS_swapon,
            libc::SYS_swapoff,
            libc::SYS_sethostname,
            libc::SYS_setdomainname,
            libc::SYS_open_by_handle_at,
            libc::SYS_userfaultfd,
            libc::SYS_unshare,
            libc::SYS_setns,
            libc::SYS_process_vm_readv,
            libc::SYS_process_vm_writev,
        ]
    }

    /// Build the deny-list program in the parent process.
    pub fn build_plan() -> SeccompPlan {
        let mut filter = Vec::new();

        // Architecture guard: anything else is killed, never allowed.
        filter.push(stmt(BPF_LD | BPF_W | BPF_ABS, OFFSET_ARCH));
        filter.push(jump(BPF_JMP | BPF_JEQ | BPF_K, AUDIT_ARCH_CURRENT, 1, 0));
        filter.push(stmt(BPF_RET | BPF_K, SECCOMP_RET_KILL_PROCESS));

        // Load the syscall number once.
        filter.push(stmt(BPF_LD | BPF_W | BPF_ABS, OFFSET_NR));

        for nr in denied_syscalls() {
            filter.push(jump(BPF_JMP | BPF_JEQ | BPF_K, nr as u32, 0, 1));
            filter.push(stmt(
                BPF_RET | BPF_K,
                SECCOMP_RET_ERRNO | (libc::EPERM as c_uint & SECCOMP_RET_DATA),
            ));
        }

        filter.push(stmt(BPF_RET | BPF_K, SECCOMP_RET_ALLOW));
        SeccompPlan { filter }
    }

    /// Install *plan* on the calling thread (child ``pre_exec`` hook).
    pub fn apply(plan: &SeccompPlan) -> Result<(), String> {
        let prog = libc::sock_fprog {
            len: plan.filter.len() as u16,
            filter: plan.filter.as_ptr() as *mut libc::sock_filter,
        };
        let ret = unsafe {
            libc::prctl(
                PR_SET_SECCOMP,
                SECCOMP_MODE_FILTER,
                &prog as *const libc::sock_fprog as *mut c_void,
                0,
                0,
            )
        };
        if ret != 0 {
            return Err(format!(
                "seccomp filter install failed: errno {}",
                std::io::Error::last_os_error().raw_os_error().unwrap_or(-1)
            ));
        }
        Ok(())
    }
}

#[cfg(target_os = "linux")]
pub use linux_impl::{apply, build_plan, SeccompPlan};
