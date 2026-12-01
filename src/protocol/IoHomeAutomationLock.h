#pragma once
#include "IoHomeCommands.h"
#include "IoHomeOneWayMode.h"
enum class IoHomeAutomationLock : uint8_t { Unknown, Free, Locked };
inline IoHomeAutomationLock ioHomeAutomationAfterAnswer(IoHomeAutomationLock current,
    IoHomeCommandExchangeResult result,uint8_t raw,bool authenticatedClose) {
    if(result==IoHomeCommandExchangeResult::ExplicitlyRejected&&(raw==0x38||raw==0x06))return IoHomeAutomationLock::Locked;
    if(result==IoHomeCommandExchangeResult::Completed&&authenticatedClose)return IoHomeAutomationLock::Free;
    return current;
}
inline IoHomeAutomationLock ioHomeAutomationAfterMode(IoHomeAutomationLock current,IoHomeOneWayMode mode) {
    return mode==IoHomeOneWayMode::Auto?IoHomeAutomationLock::Free:
        mode==IoHomeOneWayMode::Manual?IoHomeAutomationLock::Locked:current;
}
