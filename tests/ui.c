#include "ui.h"
#include <assert.h>
#include <limits.h>
#include <stdio.h>
#include <string.h>
static void show(unsigned ms){draw(ms,20261226,6,18,20);}
int main(void){
    unsigned char w[T3_SIZE]={'T','3','P','1',2,0,0,0,0,1,1,2};
    assert(receive(1)==-1);
    memcpy(frame(),w,sizeof w);
    assert(receive(1)==1 && !alerting());
    show(1);press(185,739,2);press(210,590,3);assert(ui.stage==RUNNING);
    press(427,50,4);assert(ui.night);
    w[4]=1;w[5]=1;w[9]=2;w[10]=129;memcpy(frame(),w,sizeof w);
    assert(receive(5)==2 && ui.page==AGENT && alerting() && !ui.night);
    assert(receive(6)==0);
    press(210,600,8);assert(!alerting() && ui.stage==RUNNING);
    assert(receive(9)==0 && !alerting());
    assert(expire(8508)==0 && expire(8509)==1);
    assert(receive(8510)==1 && !alerting());
    press(430,730,8511);press(119,611,8512);assert(muted());
    frame()[9]=3;assert(receive(8513)==1 && alerting());
    frame()[5]=0;frame()[4]=2;frame()[10]=1;assert(receive(8550)==1&&!alerting());
    press(302,721,8570);press(355,609,10003);assert(ui.stage==PAUSED&&ui.left_ms==1490000);
    press(345,604,12003);show(1502003);assert(ui.stage==FINISHED && ui.count==1);
    show(1503003);assert(ui.count==1);
    press(344,607,1503008);assert(ui.minutes==5&&ui.stage==RUNNING);
    show(1803008);assert(ui.stage==FINISHED && ui.count==1);
    press(50,607,1803010);assert(ui.page==CLOCK&&ui.stage==READY);
    press(150,602,UINT_MAX-1000);show(999);assert(ui.left_ms==1498000);
    for(int i=0;i<24;i++)draw(i+1001,20261227,i%7,i,59);
    assert(!ui.count);
    press(-1,-1,2000);press(480,800,2001);
    press(420,740,2002);
    language(0);show(2003);
    static unsigned int chinese[WIDTH*HEIGHT];
    memcpy(chinese,pixels(),sizeof chinese);
    press(242,140,2004);show(2005);
    assert(memcmp(chinese,pixels(),sizeof chinese));
    press(242,140,2006);show(2007);
    assert(!memcmp(chinese,pixels(),sizeof chinese));
    puts("OK: language, alert, duplicate, disconnect, mute, timer, wraparound, rollover");
}
