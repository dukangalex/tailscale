// Copyright (c) Tailscale Inc & contributors
// SPDX-License-Identifier: BSD-3-Clause

//go:build js || ts_omit_acme

package tsnet

import (
	"crypto/tls"
	"tailscale.com/client/local"
)

func getLocalClientCertificate(*local.Client, *tls.ClientHelloInfo) (*tls.Certificate, error) {
	return nil, errACMEUnavailable
}
