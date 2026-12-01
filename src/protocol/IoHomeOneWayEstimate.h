#pragma once
#include <algorithm>
#include <cmath>
#include <cstdint>

// Runtime estimate only. A complete RF burst is not measured motor movement.
// Unknown initial positions require a full end-stop run before timed positioning.
struct IoHomeOneWayEstimate {
    enum class Way:uint8_t {Disabled,Timed,Frame};
    Way way=Way::Disabled;
    bool known=false,moving=false,stopArmed=false,pending=false;
    float position=0,start=0,end=0,requested=0;
    uint32_t started=0,runMs=0,stopAt=0,ticket=0,upMs=0,downMs=0;
    uint8_t sent=0;
    void configure(Way w,uint32_t up,uint32_t down) {
        if(w!=way||up!=upMs||down!=downMs){*this={};way=w;upMs=up;downMs=down;}
    }
    bool enabled()const{return way!=Way::Disabled&&upMs&&downMs&&upMs<0x80000000U&&downMs<0x80000000U;}
    void invalidate(){known=false;moving=false;stopArmed=false;pending=false;ticket=0;}
    void otherCommand(){known=false;moving=false;stopArmed=false;} // preserve a newer command's pending ticket
    void tick(uint32_t now) {
        if(!moving)return;
        const uint32_t elapsed=now-started;
        const float fraction=runMs?std::min(1.0f,float(elapsed)/runMs):1.0f;
        position=start+(end-start)*fraction;
        if(elapsed>=runMs){position=end;moving=false;if(end==0||end==100)known=true;}
    }
    bool plan(float target,uint32_t now,uint8_t &parameter) {
        if(!enabled()||!std::isfinite(target)||target<0||target>100)return false;
        tick(now);
        if(way==Way::Frame){parameter=uint8_t(std::lround(target));return true;}
        if(!known&&target!=0&&target!=100)return false;
        parameter=known&&std::fabs(target-position)<0.05f?0xD2:target>position?100:0;
        if(!known)parameter=uint8_t(target);
        return true;
    }
    void queued(uint32_t generation,uint8_t parameter,float target) {
        stopArmed=false;pending=true;ticket=generation;sent=parameter;requested=target;
    }
    void report(uint32_t generation,bool completed,uint32_t now,bool light=false) {
        tick(now);
        if(!pending||ticket!=generation){if(completed)otherCommand();return;}
        pending=false;stopArmed=false;
        if(!completed){invalidate();return;}
        if(sent==0xD2){moving=false;return;}
        if(sent>100){otherCommand();return;}
        if(way==Way::Frame&&light){position=requested;known=true;moving=false;return;}
        start=known?position:(sent==100?0:100);position=start;end=sent;started=now;
        const uint32_t full=end>start?upMs:downMs;
        runMs=uint32_t(std::ceil(std::fabs(end-start)*full/100.0f));moving=runMs!=0;
        if(way==Way::Timed&&requested>0&&requested<100&&known) {
            // A delayed command may already have passed the target. Stop promptly;
            // do not claim the requested value or silently reverse the command.
            const float distance=end>start?requested-start:start-requested;
            const uint32_t delay=distance>0?uint32_t(std::ceil(distance*full/100.0f)):0;
            stopAt=now+delay;stopArmed=true;
        }
        if(!moving){position=end;if(end==0||end==100)known=true;}
    }
    bool stopDue(uint32_t now){tick(now);return stopArmed&&!pending&&int32_t(now-stopAt)>=0;}
};
