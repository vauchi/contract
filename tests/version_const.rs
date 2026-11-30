// SPDX-FileCopyrightText: 2026 Mattia Egloff <mattia.egloff@pm.me>
//
// SPDX-License-Identifier: AGPL-3.0-or-later

//! An app asserts at start that the contract it links is the one it was
//! built against (ADR-078 item 7). Only this crate knows its own version:
//! a dependent reading it from a lock file reads the lock of whoever
//! built last, not of what is linked (vauchi/private#1447).

/// The `version = "..."` of this package's manifest.
fn manifest_version() -> String {
    include_str!("../Cargo.toml")
        .lines()
        .skip_while(|line| line.trim() != "[package]")
        .find_map(|line| line.strip_prefix("version = \""))
        .and_then(|rest| rest.strip_suffix('"'))
        .expect("the manifest names the package version")
        .to_string()
}

// @internal
#[test]
fn the_crate_names_the_version_its_manifest_declares() {
    let numeric_parts = vauchi_contract::VERSION
        .split('.')
        .filter(|part| !part.is_empty() && part.bytes().all(|byte| byte.is_ascii_digit()))
        .count();

    assert_eq!(
        (vauchi_contract::VERSION.to_string(), numeric_parts),
        (manifest_version(), 3)
    );
}
