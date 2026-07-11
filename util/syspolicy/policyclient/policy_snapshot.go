// Copyright (c) Tailscale Inc & contributors
// SPDX-License-Identifier: BSD-3-Clause

//go:build ts_enable_syspolicy

package policyclient

import (
	"tailscale.com/util/syspolicy/pkey"
	"tailscale.com/util/syspolicy/setting"
)

// policySnapshot is an alias for [setting.Snapshot] when syspolicy is enabled.
type policySnapshot = setting.Snapshot

func GetStringArrayFromSnapshot(snapshot *PolicySnapshot, key pkey.Key) []string {
	if snapshot == nil {
		return nil
	}
	values, _ := snapshot.Get(key).([]string)
	return values
}
