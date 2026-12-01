#pragma once
#include "IoHomeFrame.h"

enum class IoHomeOneWayMode : uint8_t { None, Auto, Manual, Unknown };
struct IoHomeOneWayModeReport {
    IoHomeOneWayMode mode=IoHomeOneWayMode::None;
    uint8_t raw=0;
};
// PR264: OFM holds the six MAC bytes separately; data includes the two-byte sequence.
inline IoHomeOneWayModeReport ioHomeDecodeOneWayMode(const IoHomeFrame &f) {
    if(!(f.ctrlByte0&IOHC_CTRL0_MODE_1W)||f.commandId!=IoHomeCommand::Execute||!f.hasHmac||f.dataLen!=11)
        return {};
    const auto *d=f.data;
    if(((d[1]&0x18U)>>3)!=3||d[2]!=0xD2||d[4]||d[5]||d[6]!=0xFF||d[8]!=0xFF)return {};
    return {d[7]==0x55?IoHomeOneWayMode::Auto:d[7]==0?IoHomeOneWayMode::Manual:IoHomeOneWayMode::Unknown,d[7]};
}
