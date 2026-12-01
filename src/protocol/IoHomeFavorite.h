#pragma once
#include "IoHomeFrame.h"
#include <cstring>
namespace IoHomeFavorite {
inline bool command(IoHomeCommand c){return c==IoHomeCommand::SetStoredPosition||c==IoHomeCommand::Private2;}
enum class Status:uint8_t {Unknown,StoreQueued,ReadNeeded,ReadQueued,ObservedUnauthenticated,Verified,Rejected,Failed};
struct State {uint32_t node=0,revision=0,ticket=0;uint8_t key[16]{};uint16_t observed=0,requested=0;bool writing=false;Status status=Status::Unknown;bool valid=false;};
inline bool build(IoHomeFrame &f,bool store,uint8_t percent,uint8_t acei) {
    if(percent>100)return false;
    if(store){f.commandId=IoHomeCommand::SetStoredPosition;const uint16_t raw=uint16_t(percent)*512;
        const uint8_t data[]={1,acei,0xD8,0,uint8_t(raw>>8),uint8_t(raw),0,0};std::memcpy(f.data,data,8);f.dataLen=8;}
    else{f.commandId=IoHomeCommand::Private2;const uint8_t data[]={0xD8,0,0,0};std::memcpy(f.data,data,4);f.dataLen=4;}
    return true;
}
inline bool decode(const IoHomeFrame &f,uint16_t &raw) {
    if(f.commandId!=IoHomeCommand::Private2Response||f.dataLen!=5||ioHomeDecodeErrorResponse(f.data[0]).code!=0||f.data[3]||f.data[4])return false;
    raw=uint16_t(f.data[1])<<8|f.data[2];return raw<=0xC800;
}
}
