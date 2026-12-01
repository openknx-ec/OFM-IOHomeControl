"""Exercise production profile methods against radio command failures."""
from pathlib import Path
import os
import shlex
import subprocess
import tempfile
root=Path(__file__).resolve().parents[1]
source=(root/'src/radio/RadioSX1262.cpp').read_text()
start=source.index('RadioError RadioSX1262::setRxBandwidth(')
end=source.index('bool RadioSX1262::applyPacketParams(',start)
methods=source[start:end]
harness=r'''
#include <cassert>
#include <cstdint>
#include "radio/SX1262RxBandwidth.h"
enum class RadioError { None, Busy, InvalidParam, NotInitialized, HardwareError };
enum class RadioState { Idle, Receiving, Transmitting };
struct RadioSX1262 {
    RadioState mState=RadioState::Receiving;
    bool mInitialized=true, fail=false;
    RadioSX1262RxBandwidth mRxBandwidth=RadioSX1262RxBandwidth::Khz117_3;
    uint16_t mTxToRxSettleUs=500;
    unsigned writes=0;
    void standby(){mState=RadioState::Idle;}
    bool applyStandardModulationParams(){++writes;return !fail;}
    RadioError setRxBandwidth(RadioSX1262RxBandwidth);
    RadioError setWeakReceptionProfile(bool);
    RadioSX1262RxBandwidth rxBandwidth() const;
};
'''
main=r'''
int main(){
    RadioSX1262 r;
    assert(r.setWeakReceptionProfile(true)==RadioError::None);
    assert(r.rxBandwidth()==RadioSX1262RxBandwidth::Khz156_2 && r.mTxToRxSettleUs==750);
    r.mState=RadioState::Transmitting;auto writes=r.writes;
    assert(r.setWeakReceptionProfile(false)==RadioError::Busy && r.writes==writes);
    assert(r.mTxToRxSettleUs==750);
    r.mState=RadioState::Idle;r.fail=true;
    assert(r.setWeakReceptionProfile(false)==RadioError::HardwareError);
    assert(r.rxBandwidth()==RadioSX1262RxBandwidth::Khz156_2 && r.mTxToRxSettleUs==750);
    r.fail=false;
    assert(r.setWeakReceptionProfile(false)==RadioError::None);
    assert(r.rxBandwidth()==RadioSX1262RxBandwidth::Khz117_3 && r.mTxToRxSettleUs==500);
}
'''
with tempfile.TemporaryDirectory() as d:
    cpp=Path(d)/'profile.cpp';cpp.write_text(harness+methods+main)
    exe=Path(d)/'profile'
    subprocess.run(shlex.split(os.environ.get('CXX','c++'))+['-std=c++17','-I'+str(root/'src'),str(cpp),'-o',str(exe)],check=True)
    subprocess.run([str(exe)],check=True)
print('SX1262 profile: preset, restoration, busy and failed modulation passed')
