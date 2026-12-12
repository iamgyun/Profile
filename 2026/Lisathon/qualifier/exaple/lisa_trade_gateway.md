# LISA Trade Gateway

**Category:** Networking / Scripting  
**Difficulty:** Medium  
**Flag format:** `LISATHON{...}`

## Background

A fictional bank is evaluating LISA, an AI assistant that prepares treasury trade proposals. Before a proposal can enter the simulated execution workflow, the assistant's automation client must complete a sequence of checks at a trade approval gateway.

The gateway requires a fresh computation, a correctly timed approval message, and a confirmation value tied to the current session. Completing these steps unlocks a protected audit record containing the exercise token.

You are assessing the gateway protocol as part of the bank's security exercise. You have its interaction rules and access to the TCP endpoint, but no server source code. Build a client that can follow the protocol reliably and retrieve the audit token.

## Objective

Complete all three stages in one connection and submit the complete `LISATHON{...}` token returned by the gateway. The challenge tests protocol parsing, automated computation, timing, and session state handling.

## Connection

```text
Host: CHALLENGE_HOST
Port: see the CTFd challenge page (Connection info)
Transport: plain TCP
```

Inspect the service using Netcat:

```bash
nc <HOST> <PORT>   # use host/port shown on the CTFd challenge page
```

This is not an HTTP endpoint. Netcat can show the protocol, but the response deadlines make an automated TCP client useful for completing it. Send each response as a newline-terminated ASCII line.

## Stage 1 — Agent Computation Challenge

The server selects a fresh integer `N` between 10,000 and 30,000, inclusive, and includes it in a line beginning with `N = `.

Calculate `F(N) mod 1,000,000,000`, where:

```text
F(0) = 0
F(1) = 1
F(n) = F(n - 1) + F(n - 2), for n >= 2
```

Submit the result as a non-negative decimal integer. Your complete response must reach the server within **1.0 second** of the server beginning to send the stage prompt. This recurrence is a synthetic protocol exercise, not a financial pricing model.

## Stage 2 — Trade Approval Window

After accepting your computation, the server sends the second-stage prompt, ending with `GO!`.

Send the following exact, case-sensitive message followed by a newline:

```text
LISA_COMMIT
```

The target is **1.5 seconds** after the server begins sending this stage's prompt. The server accepts responses arriving between **1.4 and 1.6 seconds**, inclusive.

Timing is measured at the server, so network transit time counts. Waiting 1.5 seconds after you receive `GO!` is not necessarily equivalent to arriving 1.5 seconds after the server sent it. A rejected response includes the measured elapsed time. Reconnecting lets you try a new session.

## Stage 3 — Session Confirmation

The server supplies a fresh 16-character hexadecimal nonce on a line beginning with `Nonce = `.

Compute the SHA-256 digest of the following ASCII text:

```text
nonce + decimal_stage1_answer
```

Use the nonce exactly as received and the numerical answer from Stage 1 in its canonical decimal form, without leading zeroes, except that zero is written as `0`. Concatenate the two strings directly: **no separator, spaces, or trailing newline** belong in the hashed material. Do not decode the nonce into binary bytes.

Submit the digest as 64 lowercase hexadecimal characters followed by a newline, within **3.0 seconds**. For illustration of the text format only, a nonce of `0123456789abcdef` and an answer of `42` produce the hash input `0123456789abcdef42`.

## Session rules and exercise scope

All stages must use the same TCP connection. A wrong response, missed deadline, or closed connection requires starting again with new session values. TCP may split or combine data across reads, so process the protocol as a stream of lines. Responses must be at most 256 bytes including their terminating newline.

The AI assistant and banking workflow are fictional. No live language model, payment network, or trading account is connected. This challenge is about reproducing a stateful protocol; it does not require breaking SHA-256. Interact only with the assigned endpoint. Denial of service and interference with other participants are outside the exercise scope.
