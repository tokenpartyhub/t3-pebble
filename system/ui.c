#include "ui.h"
#include "glyphs.inc"
typedef unsigned int U;
static int english;
void language(int en){english=!!en;}
#define TEXT(zh,en) (english ? (en) : (zh))
static U fb[WIDTH*HEIGHT];
struct Timer ui={.minutes=25, .left_ms=1500000};
static int values[3]={-1,-1,-1};
static unsigned char wire[T3_SIZE],rows[32];
static int connected,busy,ask,alert,silent,list_page=-1;
static U seen,stamp;
unsigned char *frame(void){return wire;}
int alerting(void){return alert;}
int muted(void){return silent;}
int expire(U ms){
    if(!connected||ms-stamp<8500)return 0;
    connected=busy=ask=alert=0;list_page=-1;return 1;
}
int receive(U ms){
    if(wire[0]!='T'||wire[1]!='3'||wire[2]!='P'||wire[3]!='1')return -1;
    int total=wire[4]+wire[5],dirty=!connected||wire[4]!=busy||wire[5]!=ask;
    for(int i=0;i<32;i++){
        int id=wire[10+i]&127;
        if(i<total?(!id||id>99||((wire[10+i]>>7)!=(i<wire[5]))):wire[10+i]!=0)return -1;
        dirty|=wire[10+i]!=rows[i];
    }
    U tag=((U)wire[6]<<24)|((U)wire[7]<<16)|((U)wire[8]<<8)|wire[9];
    if(!tag || (seen && tag!=seen && connected && (int)(tag-seen)<0 && seen-tag<1024))return -1;
    connected=1;stamp=ms;busy=wire[4];ask=wire[5];
    for(int i=0;i<32;i++)rows[i]=wire[10+i];
    if(list_page*4>=total)list_page=-1;
    if(!ask)alert=0;
    if(ask&&tag!=seen){
        seen=tag;alert=1;list_page=-1;ui.page=AGENT;ui.night=0;
        return silent?1:2;
    }
    seen=tag;
    return dirty;
}
static const int lengths[]={5,25,45};
static U bg=0x102c2c, fg=0xfff5dc, mint=0xaacbc1, coral=0xffa762, sheet=0x214140;

U *pixels(void){return fb;}
static U blend(U a,U b,unsigned int n){
    U rb=((a&0xff00ff)*(256-n)+(b&0xff00ff)*n)>>8;
    U g=((a&0xff00)*(256-n)+(b&0xff00)*n)>>8;
    return (rb&0xff00ff)|(g&0xff00);
}
static int min(int a,int b){return a<b?a:b;}
static int max(int a,int b){return a>b?a:b;}
static void span(int x,int end,int y,U color){
    if((U)y>=HEIGHT)return;
    end=min(end,WIDTH);
    for(int i=max(0,x);i<end;i++)fb[y*WIDTH+i]=color;
}
static void box(int x,int y,int w,int h,int r,U color){
    int a=r;
    for(int j=0;j<(h+1)/2;j++){
        int k=max(0,r-1-j);
        while(a>0 && (r-a+1)*(r-a+1)+k*k<=r*r)a--;
        span(x+a,x+w-a,y+j,color);
        span(x+a,x+w-a,y+h-1-j,color);
    }
}
static void circle(int x,int y,int r,U color){
    int a=r;
    for(int j=0;j<=r;j++){
        while(a*a+j*j>r*r+r/2)a--;
        span(x-a,x+a+1,y+j,color);
        if(j)span(x-a,x+a+1,y-j,color);
    }
}
static void line(int x,int y,int ex,int ey,int r,U color){
    int dx=ex-x,dy=ey-y,l=max(max(dx,-dx),max(dy,-dy));
    for(int i=0;i<=l;i++)circle(x+dx*i/max(l,1),y+dy*i/max(l,1),r,color);
}
static void tri(int x0,int y0,int x1,int y1,int x2,int y2,U col){
    if(y0>y1){tri(x1,y1,x0,y0,x2,y2,col);return;}
    if(y1>y2){tri(x0,y0,x2,y2,x1,y1,col);return;}
    if(y2==y0)return;
    for(int y=y0;y<y2;y++){
        int a=x0+(x2-x0)*(y-y0)/(y2-y0);
        int b=y<y1?x0+(x1-x0)*(y-y0)/(y1-y0):x1+(x2-x1)*(y-y1)/(y2-y1);
        span(min(a,b),max(a,b)+1,y,col);
    }
}
static const struct glyph *next(const char **s,int size){
    const unsigned char *p=(const unsigned char *)*s;
    int code=*p++;
    if(code>=224){code=((code&15)<<12)|((p[0]&63)<<6)|(p[1]&63);p+=2;}
    else if(code>=192){code=((code&31)<<6)|(*p++&63);}
    *s=(const char *)p;
    int k=size*65536+code;
    int lo=0, hi=sizeof(glyphs)/sizeof(*glyphs);
    while(lo<hi){
        int i=(lo+hi)/2;
        if(glyphs[i].key==k)return glyphs+i;
        if(glyphs[i].key<k)lo=i+1;else hi=i;
    }
    return glyphs;
}
static int width(const char *s){int w=0;while(*s) w+=next(&s,30)->advance;return w;}
static void letter(const struct glyph *g,int cx,int cy,U col){
    for(int i=0;i<g->w*g->h;i++){
        int a=(ink[g->at+i/2]>>((1-i%2)*4))&15;
        if(!a)continue;
        int x=cx-g->w/2+i%g->w, y=cy-g->h/2+i/g->w;
        if((U)x>=WIDTH || (U)y>=HEIGHT)continue;
        U *t=&fb[y*WIDTH+x];*t=a==15?col:blend(*t,col,a*17);
    }
}
static void label(int cx,int y,const char *s,U col){
    int x=cx-width(s)/2;
    while(*s){
        const struct glyph *g=next(&s,30);
        letter(g,x+g->advance/2,y,col);x+=g->advance;
    }
}
static void num(int cx,int y,int n,const char *suffix,U color){
    char b[32],*s=b;
    if(n<0)*s++='-',*s++='-';
    else{
        if(n>=100)*s++='0'+n/100%10;
        if(n>=10)*s++='0'+n/10%10;
        *s++='0'+n%10;
    }
    while(*suffix)*s++=*suffix++;
    *s=0;label(cx,y,b,color);
}
static void digits(int y,int a,int b,int size){
    int d[]={a/10,a%10,b/10,b%10};
    for(int i=0;i<4;i++){
        int x[]={-98,-40,40,98};
        char buf[]={'0'+d[i],0};const char *p=buf;
        letter(next(&p,size),240+x[i]*size/100,y,fg);
    }
    for(int k=-1;k<=1;k+=2)circle(240,y+k*size/7,size/15,coral);
}
// A small deterministic landscape. No texture or filesystem reads at runtime.
static U seed;
static int randn(int n){seed=1664525*seed+1013904223;return (seed>>12)%n;}
static void pine(int x,int y,int h,U color){
    for(int k=0;k<4;k++){
        int w=h*(11+k*3)/100;
        int top=y-h+k*h/6;
        tri(x,top,x-w,top+2*h/5,x+w,top+2*h/5,color);
    }
    box(x-1,y-h/3,3,h/3+1,0,color);
}
static void vista(void){
    seed=215;
    int night=ui.night;
    U haze=night?0x406074:0xffca8f, sky=night?0x204054:0x407d76;
    U far=night?0x405269:0x92a98a, near=night?0x233d50:0x477d70;
    U lake=night?0x315269:0x69a599,forest=night?0x142d3c:0x245752;
    for(int y=253;y<405;y++){
        U c=y<335?blend(bg,sky,(y-253)*256/82):blend(sky,haze,(y-335)*256/70);
        span(0,480,y,c);
    }
    for(int i=0;i<(night?42:12);i++){
        int x=randn(480),y=278+randn(58);
        circle(x,y,randn(2),blend(sky,fg,100+randn(100)));
    }
    circle(318,366,37,night?0xfff3cc:0xffdf8e);
    if(night)circle(305,354,33,0x284859);
    for(int i=0;i<6;i++){
        int x=35+randn(400),y=342+randn(36);
        box(x,y,25+randn(30),2,1,blend(fb[y*480+x],fg,80));
    }
    int peaks[][13]={{361,343,361,328,362,350,370,385,396,377,352,373,338},
                      {388,375,388,376,383,399,394,405,400,385,378,399,380}};
    for(int l=0;l<2;l++)for(int x=0;x<480;x++){
        int i=x/40;
        int y=peaks[l][i]+(peaks[l][i+1]-peaks[l][i])*(x%40)/40+randn(3);
        for(int j=y;j<414;j++)fb[j*480+x]=l?near:far;
    }
    for(int y=414;y<506;y++){
        span(0,480,y,blend(lake,forest,(y-414)*2));
        for(int i=0;i<3;i++){
            int x=318+randn(52)-26;
            span(x-5,x+randn(22),y,blend(fb[y*480+x],haze,40+randn(90)));
        }
        int x=randn(480);span(x,x+randn(70),y,blend(lake,fg,35));
    }
    for(int i=0;i<150;i++){
        int x=randn(480),d=max(0, max(278-x,x-370));
        if(!d)continue;
        int y=417+d/10;
        pine(x,y,4+randn(6)+d/6,forest);
        span(x<300?0:x,x<300?x:480,y,forest);
    }
    tri(-30,424,-30,520,361,520,forest);
    tri(510,415,510,515,296,515,forest);
    for(int i=0;i<45;i++){
        int x=randn(178)-20;
        pine(x,469+randn(20),29+randn(50),0x143b38);
    }
    for(int i=0;i<22;i++){
        int x=randn(104)+401;
        pine(x,493+randn(13),32+randn(72),bg);
    }
    for(int x=0;x<480;x++){
        int top=464+min(x,480-x)*45/240+randn(4);
        for(int y=top;y<525;y++)fb[y*480+x]=bg;
    }
    // A lit cabin on the lakeshore.
    box(146,447,61,28,0,0x193735);
    box(154,422,6,22,0,0x18302f);
    tri(138,447,153,425,184,447,0xb95d36);
    tri(153,425,184,447,192,425,0xb95d36);
    tri(172,447,192,425,214,447,0xffac62);
    box(177,447,30,28,0,0xda7843);
    box(187,451,10,24,1,0xffdd8e);
    box(151,451,15,11,1,0xffd687);
    box(157,451,2,11,0,0x663f31);
    pine(124,477,120,bg);pine(77,480,88,bg);pine(226,490,60,bg);
    for(int i=0;i<5;i++)circle(157-i*3,415-i*5,1+i/2,blend(near,fg,112));
    for(int i=0;i<3;i++){
        int x=201+i*22,y=312+i%2*11;
        line(x-6,y-3,x,y,1,mint);line(x,y,x+5,y-5,1,mint);
    }
}
static void header(const char *title){
    circle(44,51,15,coral);
    circle(36,47,3,bg);
    line(47,32,54,26,3,mint);
    line(48,32,60,30,2,mint);
    label(74+width(title)/2,50,title,fg);
    if(ui.night){
        circle(429,49,10,fg);
        for(int i=0;i<120;i+=15)line(429+dial[i][0]/10,49+dial[i][1]/10,429+dial[i][0]/8,49+dial[i][1]/8,2,fg);
    }else{circle(429,49,19,mint);circle(437,40,17,bg);}
}
static void nav(void){
    const char *names[]={TEXT("会话","Tasks"),TEXT("时钟","Clock"),TEXT("计时","Timer"),TEXT("状态","Status")};
    span(29,451,687,sheet);span(29,451,688,sheet);
    for(int i=0;i<4;i++){
        int x=60+i*120,y=725;
        U c=(int)ui.page==i?coral:mint;
        if(i==0){
            box(x-19,y-14,38,29,8,c);box(x-15,y-10,30,21,5,bg);
            tri(x-12,y+10,x-12,y+20,x,y+10,c);
            for(int a=-1;a<=1;a++)circle(x+a*8,y,2,c);
            if(ask)circle(x+23,y-15,6,coral);
        }else if(i==1){
            circle(x,y,17,c);circle(x,y,13,bg);
            line(x,y,x,y-7,2,c);line(x,y,x+6,y+3,2,c);
        }else if(i==2){
            circle(x,y+2,16,c);circle(x,y+2,12,bg);line(x-4,y-19,x+4,y-19,2,c);
            line(x,y+2,x+5,y-5,2,c);
        }else for(int j=0;j<3;j++)box(x-15+12*j,y-3-j*6,6,17+6*j,3,c);
        label(x,770,names[i],c);
    }
}
static void button(int x,int w,const char *s,int primary){
    box(x,552,w,99,30,primary?coral:sheet);
    label(x+w/2,601,s,primary?bg:fg);
}
static void home(int date,int weekday,int hour,int minute){
    header("T3 Pebble");
    vista();
    digits(151,hour,minute,150);
    if(date>=20240101){
        const char *week[]={TEXT("周日","Sun"),TEXT("周一","Mon"),TEXT("周二","Tue"),TEXT("周三","Wed"),TEXT("周四","Thu"),TEXT("周五","Fri"),TEXT("周六","Sat")};
        int m=date/100%100,d=date%100;
        char md[]={'0'+m/10,'0'+m%10,' ', '/', ' ','0'+d/10,'0'+d%10,0};
        label(185,245,md,mint);circle(263,245,3,coral);label(316,245,week[weekday],mint);
    }else label(240,248,TEXT("请先校时","Set the clock"),coral);
    box(28,552,424,99,30,coral);
    tri(108,584,108,618,134,601,bg);
    if(ui.stage==READY){
        label(198,601,ui.minutes==5?TEXT("休息","Break"):TEXT("专注","Focus"),bg);
        num(307,601,ui.minutes,TEXT(" 分钟"," min"),bg);
    }else{
        label(198,601,ui.stage==PAUSED?TEXT("暂停中","Paused"):TEXT("计时中","Timing"),bg);
        num(325,601,(ui.left_ms+59999)/60000,TEXT(" 分钟"," min"),bg);
    }
}
static void timer(void){
    int total=ui.minutes*60000, sec=(ui.left_ms+999)/1000;
    int done=ui.stage==FINISHED;
    header(done?TEXT("计时结束","Time is up"):ui.minutes==5?TEXT("休息一下","Take a break"):TEXT("专注计时","Focus timer"));
    for(int i=0;i<120;i++){
        int j=(i+1)%120;
        line(240+dial[i][0],280+dial[i][1],240+dial[j][0],280+dial[j][1],5,
             done?coral:(U)(i*total)<ui.left_ms*120?mint:sheet);
    }
    if(done){
        circle(240,221,45,coral);
        line(219,220,235,236,5,bg);line(235,236,262,207,5,bg);
        label(240,309,ui.minutes==5?TEXT("休息结束","Break over"):TEXT("专注完成","Focus complete"),fg);
    }else{
        label(240,196,ui.stage==PAUSED?TEXT("已暂停","Paused"):ui.stage==RUNNING?TEXT("剩余时间","Time left"):TEXT("准备开始","Ready"),mint);
        digits(279,sec/60,sec%60,110);
    }
    num(240,done?368:364,ui.count,TEXT(" 次专注",ui.count==1?" focus session":" focus sessions"),mint);
    if(ui.stage==READY){
        for(int i=0;i<3;i++){
            int x=28+145*i;
            box(x,465,134,76,24,sheet);
            num(x+67,503,lengths[i],TEXT(" 分"," min"),ui.minutes==lengths[i]?coral:fg);
        }
        button(28,424,ui.minutes==5?TEXT("开始休息","Start break"):TEXT("开始专注","Start focus"),1);
    }else{
        button(28,158,done?TEXT("返回","Back"):TEXT("重置","Reset"),0);
        button(198,254,done?(ui.minutes==5?TEXT("专注 25 分钟","Focus 25 min"):TEXT("休息 5 分钟","Break 5 min")):ui.stage==PAUSED?TEXT("继续","Resume"):TEXT("暂停","Pause"),1);
    }
}
static void status(void){
    header(TEXT("设备状态","Status"));
    const char *titles[]={TEXT("处理器","CPU"),TEXT("内存","RAM"),TEXT("存储","Disk")};
    box(28,104,424,76,24,sheet);
    label(240,142,TEXT("语言 · English","Language · 中文"),fg);
    for(int i=0;i<3;i++){
        int y=223+111*i;
        label(76,y,titles[i],mint);num(390,y,values[i],"%",fg);
        box(31,y+36,418,16,8,sheet);
        if(values[i]>0)box(31,y+36,max(16,418*values[i]/100),16,8,values[i]>85?coral:mint);
    }
    button(28,424,silent?TEXT("提示音已关 · 点击开启","Sound off · Tap to unmute"):TEXT("提示音已开 · 点击关闭","Sound on · Tap to mute"),0);
}
void metrics(int cpu,int ram,int disk){
    int next[]={cpu,ram,disk};
    for(int i=0;i<3;i++)values[i]=(U)next[i]<=100?next[i]:-1;
}
static void big(int cx,int n,U color){
    if(n<0){box(cx-27,161,54,10,5,mint);return;}
    int count=n>99?3:n>9?2:1;
    for(int i=count-1;i>=0;i--){
        char buf[]={'0'+n%10,0};const char *p=buf;n/=10;
        letter(next(&p,110),cx+(2*i-count+1)*32,165,color);
    }
}
static void agent(void){
    header("T3 Code");
    circle(270,50,6,connected?0x88deb1:coral);
    label(331,50,connected?TEXT("已连接","Online"):TEXT("未连接","Offline"),mint);
    if(list_page>=0){
        for(int i=0;i<4;i++){
            int j=i+list_page*4;if(j>=32||!rows[j])break;
            int id=rows[j]&127,y=155+i*106;
            char code[]={'#','0'+id/10,'0'+id%10,0};
            box(28,y-46,424,92,22,sheet);
            label(98,y,code,fg);label(338,y,rows[j]&128?TEXT("等你回答","Waiting"):TEXT("工作中","Working"),rows[j]&128?coral:mint);
        }
        button(28,199,TEXT("返回","Back"),0);
        int more=(list_page+1)*4<min(32,busy+ask);
        button(241,211,more?TEXT("下一页","Next"):TEXT("第一页","First"),1);
        return;
    }
    vista();
    big(122,connected?busy:-1,fg);big(358,connected?ask:-1,ask?coral:fg);
    box(239,132,2,105,1,sheet);
    label(122,245,TEXT("工作中","Working"),mint);label(358,245,TEXT("等你回答","Waiting"),ask?coral:mint);
    if(alert)button(28,424,TEXT("有新提问 · 知道了","New question · Got it"),1);
    else if(!connected)label(240,601,TEXT("等待电脑连接","Waiting for computer"),mint);
    else if(!busy&&!ask)label(240,601,TEXT("暂无工作会话","No active sessions"),mint);
    else button(28,424,busy+ask>32?TEXT("查看前 32 个会话","First 32 tasks"):TEXT("查看会话","View tasks"),ask!=0);
}
static void tick(U ms){
    if(ui.stage!=RUNNING)return;
    U elapsed=ms-ui.mark;
    ui.mark=ms;
    if(elapsed<ui.left_ms){ui.left_ms-=elapsed;return;}
    ui.left_ms=0;ui.stage=FINISHED;if(!alert)ui.page=FOCUS;
    if(ui.minutes!=5)ui.count++;
}
static void reset(int minutes){
    ui.minutes=minutes;ui.left_ms=minutes*60000;ui.stage=READY;
}
void press(int x,int y,U ms){
    if((U)x>=WIDTH||(U)y>=HEIGHT)return;
    int was=ui.stage;tick(ms);
    if(was==RUNNING && ui.stage==FINISHED)return;
    if(x>=380&&y<100){ui.night=!ui.night;return;}
    if(ui.page==AGENT && y>=552 && y<651 && x>=28 && x<452){
        if(alert)alert=0;
        else if(list_page>=0){
            if(x<230)list_page=-1;
            else list_page=(list_page+1)*4<min(32,busy+ask)?list_page+1:0;
        }else if(connected&&(busy||ask))list_page=0;
        return;
    }
    if(y>=686 && (ui.page!=FOCUS || ui.stage!=FINISHED)){
        ui.page=x/120; list_page=-1;return;
    }
    if(ui.page==AGENT)return;
    if(ui.page==STATUS){
        if(y>=104&&y<180&&x>=28&&x<452)language(!english);
        if(y>=552&&y<651&&x>=28&&x<452)silent=!silent;
        return;
    }
    if(ui.stage==FINISHED&&ui.page==FOCUS){
        if(y>=552&&y<651&&x>=28&&x<452){
            int next=ui.minutes==5?25:5;
            if(x<186){reset(25);ui.page=CLOCK;}
            if(x>=198){reset(next);ui.stage=RUNNING;ui.mark=ms;}
        }
        return;
    }
    if(ui.page==FOCUS && ui.stage==READY && y>=458&&y<546){
        reset(lengths[x/160]);return;
    }
    if(y<552||y>=651||x<28||x>=452)return;
    if(ui.page==CLOCK){
        ui.page=FOCUS;
        if(ui.stage!=READY)return;
    }else if(ui.stage!=READY){
        if(x<186){reset(ui.minutes);return;}
        if(x<198)return;
    }
    ui.stage=ui.stage==RUNNING?PAUSED:RUNNING;ui.mark=ms;
}
void draw(U ms,int date,int weekday,int hour,int minute){
    if(ui.day!=date){ui.day=date;ui.count=0;}
    tick(ms);
    box(0,0,WIDTH,HEIGHT,0,bg);
    if(ui.page==AGENT)agent();
    if(ui.page==CLOCK)home(date,weekday,hour,minute);
    if(ui.page==FOCUS)timer();
    if(ui.page==STATUS)status();
    if(ui.stage!=FINISHED||ui.page!=FOCUS)nav();
    else label(240,738,TEXT("点击上方按钮继续","Tap a button above"),mint);
    if(ui.night) for(int i=0;i<WIDTH*HEIGHT;i++)fb[i]=blend(0,fb[i],146);
}
