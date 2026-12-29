// SPDX-FileCopyrightText: 2026 Mattia Egloff <mattia.egloff@pm.me>
//
// SPDX-License-Identifier: AGPL-3.0-or-later

use serde_json::json;
use vauchi_contract::{EventJsonError, MAX_EVENT_INPUT_VALUE_BYTES, event_from_json};

// @internal
#[test]
fn input_value_at_cap_is_accepted_and_one_byte_over_is_rejected() {
    let at_cap = json!({
        "ValueChanged": {
            "surface_id": "guided_enrollment",
            "binding_id": "guided_offer_0",
            "value": {"text": "a".repeat(MAX_EVENT_INPUT_VALUE_BYTES)},
        }
    })
    .to_string();
    assert!(event_from_json(&at_cap).is_ok());

    let over_cap = json!({
        "ValueChanged": {
            "surface_id": "guided_enrollment",
            "binding_id": "guided_offer_0",
            "value": {"text": "a".repeat(MAX_EVENT_INPUT_VALUE_BYTES + 1)},
        }
    })
    .to_string();
    assert_eq!(
        event_from_json(&over_cap),
        Err(EventJsonError::InputValueTooLarge)
    );
}
