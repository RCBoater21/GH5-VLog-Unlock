# Technical notes: what is demonstrated and what is not

The original GH5 v2.7 research by **@dm4uz3** discovered the two 16-bit service memory writes. This repository packages a faithful reproduction of that procedure.

## USB interface

- Vendor/product ID: `04DA:2370` **in service mode** (normal USB connection may be `04DA:2382`)
- Interface class/subclass/protocol: `ff/a0/b0`
- Endpoints: bulk OUT `0x01`, bulk IN `0x82`, interrupt IN `0x83`
- Request transport: vendor control (`0x40`, request `0`, value `0`, index `0`) → send request to `0x01` → control index `1` → read response type byte at `0x82` → control index `1` → read complete reply at `0x82`
- Read block: opcode `0x5C`, 1 KiB per block, 1,030-byte request/reply frames
- Write halfword: opcode `0x9C`, 16-byte frame, little-endian address and value
- Frame checksum: sum of bytes `[1:-2]` modulo `256`; byte 15 is zero

Golden write frames (spaces added for legibility):

```text
0x05F0F2CC <- 1 : 08 00 ff 9c cc f2 f0 05 01 00 00 00 00 00 4f 00
0x04030000 <- 1 : 08 00 ff 9c 00 00 03 04 01 00 00 00 00 00 a3 00
```

## Memory map (researched GH5 firmware 2.7)

| Location | Interpretation | Confidence |
| --- | --- | --- |
| `0x0402C020` | `DC-GH5` model string | Observed by both research setups |
| `0x04070000` | `0x0270` firmware halfword | Observed on original researched body and second GH5 |
| `0x04030000` | Live V-Log L enable gate | Observed in original experiment and reproduction |
| `0x05F0F2CC` | Save/persistence-related flag | Correlated with persisted activation, mechanism unknown |

**This method is not shown to work on 2.8, 2.6, GH5S, GH5 II, G9, or other models.** Do not extrapolate the addresses.

## Why persistence appears to work

Setting only `0x04030000` enabled V-Log L in the researcher's running session but reverted after shutdown. Setting `0x05F0F2CC` *first*, followed by the gate, waiting ~30 seconds and shutting down normally produced an activation that survived battery removal in two separately reported experiments.

No one in these experiments demonstrated **where** Panasonic stores the backing state. EEPROM, flash or other nonvolatile storage are hypotheses, not confirmed destinations of the USB writes. The USB client itself issues writes to addresses in the running camera's memory map, not raw EEPROM writes.

## What this project does not prove

- Long-term endurance, all GH5 batches, other firmware revisions, future firmware upgrades, compatibility with Panasonic software updates, or reversibility.
- That a display of the V-Log L menu entry alone proves every recording feature works; test actual footage separately.
- That the service-mode ROM backup option is guaranteed to restore the V-Log entitlement.
