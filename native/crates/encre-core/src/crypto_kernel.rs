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

//! HKDF-SHA256 (RFC 5869) key-derivation kernel used for machine binding.
//!
//! Built on the audited `hmac`, `hkdf`, and `sha2` crates. The Extract step is
//! exactly `HMAC-Hash(salt, IKM)` per RFC 5869 §2.2; the Expand step uses the
//! `hkdf` crate.

use hkdf::Hkdf;
use hmac::{Hmac, Mac};
use sha2::Sha256;

type HmacSha256 = Hmac<Sha256>;

/// Performs the RFC 5869 Extract step, returning the pseudorandom key (PRK):
/// `PRK = HMAC-Hash(salt, IKM)`.
pub fn hkdf_sha256_extract(salt: &[u8], ikm: &[u8]) -> Vec<u8> {
    let mut mac = HmacSha256::new_from_slice(salt)
        .expect("HMAC accepts any key length per RFC 2104");
    mac.update(ikm);
    mac.finalize().into_bytes().to_vec()
}

/// Performs the RFC 5869 Expand step, deriving `length` output bytes from the PRK.
///
/// # Errors
///
/// Returns an error if `prk` is not a valid Extract output (at least 32 bytes),
/// or if `length` exceeds the RFC 5869 limit of `255 * 32` bytes.
pub fn hkdf_sha256_expand(prk: &[u8], info: &[u8], length: usize) -> Result<Vec<u8>, String> {
    let hk = Hkdf::<Sha256>::from_prk(prk).map_err(|e| format!("invalid PRK: {e}"))?;
    let mut okm = vec![0u8; length];
    hk.expand(info, &mut okm)
        .map_err(|e| format!("HKDF-Expand failed: {e}"))?;
    Ok(okm)
}
