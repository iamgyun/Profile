# Bench logger capture format (TLG1)

Little endian.

    magic "TLG1" | u32 tick_ns | u32 bitrate | u64 capture_start_unix
    records until end of file: u16 tick | u16 can_id | u8 dlc | data[dlc]

- `tick` is a free-running 16-bit counter in units of tick_ns. It wraps. The
  logger writes no marker when it does.
- The stamp is taken at the END of the frame.
- Classical CAN, 11-bit identifiers, one channel. A frame occupies
  44 + 8 * dlc bit times plus stuff bits, followed by 3 bit times of
  intermission before the next frame may start.
- No error frames were seen during this capture and no frame was lost.

## Payload convention on this vehicle
Byte 6, low nibble: message counter, +1 per frame of that identifier
(it starts again from 0 when the sending control unit restarts).
Byte 7: XOR of bytes 0..6 and the low byte of the identifier.
