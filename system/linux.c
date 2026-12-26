// fbdev + evdev frontend. No display server, device tree edits or background service needed.
#define _GNU_SOURCE
#include "ui.h"
#include <arpa/inet.h>
#include <errno.h>
#include <fcntl.h>
#include <linux/fb.h>
#include <linux/input.h>
#include <poll.h>
#include <signal.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/ioctl.h>
#include <sys/mman.h>
#include <sys/statvfs.h>
#include <time.h>
#include <unistd.h>

static volatile sig_atomic_t stopped;
static void stop(int n){(void)n;stopped=1;}
static unsigned now_ms(void){
    struct timespec ts;
    clock_gettime(CLOCK_MONOTONIC,&ts);
    return (unsigned)ts.tv_sec*1000u+ts.tv_nsec/1000000;
}
static int enabled(const char *key){
    const char *v=getenv(key);return v && !strcmp(v,"1");
}
static struct fb_var_screeninfo info;
static struct fb_fix_screeninfo fix;
static unsigned char *video;
static unsigned rgb[3][256], alpha;
static int init_video(void){
    int fd=open("/dev/fb0",O_RDWR);
    if(fd<0||ioctl(fd,FBIOGET_VSCREENINFO,&info)<0||ioctl(fd,FBIOGET_FSCREENINFO,&fix)<0){
        perror("fb0");return -1;
    }
    unsigned bpp=info.bits_per_pixel;
    fprintf(stderr,"fb0: %ux%u, %u bpp, stride %u, offset (%u,%u)\n",
            info.xres,info.yres,bpp,fix.line_length,info.xoffset,info.yoffset);
    if(info.xres!=WIDTH||info.yres!=HEIGHT||(bpp!=16&&bpp!=32)||
       fix.type!=FB_TYPE_PACKED_PIXELS||fix.visual!=FB_VISUAL_TRUECOLOR||
       ((uint64_t)info.xoffset+WIDTH)*(bpp/8)>fix.line_length||
       ((uint64_t)info.yoffset+HEIGHT)*fix.line_length>fix.smem_len){
        fprintf(stderr,"Requires 480x800 packed 16/32-bit truecolor fb0.\n");return -1;
    }
    struct fb_bitfield channel[]={info.red,info.green,info.blue,info.transp};
    for(int k=0;k<4;k++){
        unsigned n=channel[k].length, shift=channel[k].offset;
        if(k==3&&!n)break;
        if(!n||n>8||shift>bpp-n||channel[k].msb_right)return -1;
        if(k==3)alpha=((1u<<n)-1)<<shift;
        else for(unsigned i=0;i<256;i++)rgb[k][i]=(i>>(8-n))<<shift;
    }
    video=mmap(NULL,fix.smem_len,PROT_READ|PROT_WRITE,MAP_SHARED,fd,0);
    close(fd);
    if(video==MAP_FAILED){perror("fb mmap");return -1;}
    return 0;
}
static void present(void){
    unsigned *src=pixels();
    for(int y=0;y<HEIGHT;y++){
        unsigned char *row=video+(y+info.yoffset)*fix.line_length+info.xoffset*(info.bits_per_pixel/8);
        for(int x=0;x<WIDTH;x++){
            unsigned c=*src++;
            uint32_t pixel=rgb[0][c>>16]|rgb[1][c>>8&255]|rgb[2][c&255]|alpha;
            if(info.bits_per_pixel==16){uint16_t p=pixel;memcpy(row+2*x,&p,2);}
            else memcpy(row+4*x,&pixel,4);
        }
    }
}
// Old Linux kernels expose two 32-bit time fields to ARM32 evdev clients,
// including when the linked C library uses 64-bit time_t.
struct wire_event {long sec,usec;uint16_t type,code;int32_t value;};
static struct input_absinfo axes[2];
static int mt,slots,swap,ix,iy;
static int touch_fd(const char *path){
    int fd=open(path,O_RDONLY|O_NONBLOCK);
    if(fd<0)return -1;
    mt=ioctl(fd,EVIOCGABS(ABS_MT_POSITION_X),&axes[0])==0&&
       ioctl(fd,EVIOCGABS(ABS_MT_POSITION_Y),&axes[1])==0;
    struct input_absinfo slot_axis;
    slots=mt&&ioctl(fd,EVIOCGABS(ABS_MT_SLOT),&slot_axis)==0;
    if(!mt && (ioctl(fd,EVIOCGABS(ABS_X),&axes[0])<0||ioctl(fd,EVIOCGABS(ABS_Y),&axes[1])<0)){
        close(fd);return -1;
    }
    if(axes[0].maximum<=axes[0].minimum||axes[1].maximum<=axes[1].minimum){close(fd);return -1;}
    fprintf(stderr,"%s: x %d..%d y %d..%d, MT=%d\n",path,axes[0].minimum,axes[0].maximum,axes[1].minimum,axes[1].maximum,mt);
    return fd;
}
static int find_touch(void){
    const char *p=getenv("PEBBLE_INPUT");
    if(p)return touch_fd(p);
    int fd=touch_fd("/dev/input/touchscreen");
    for(int i=0;fd<0&&i<16;i++){
        char path[64];snprintf(path,sizeof path,"/dev/input/event%d",i);
        fd=touch_fd(path);
    }
    return fd;
}
static int coord(int k,int v,int size,int invert){
    int64_t lo=axes[k].minimum,hi=axes[k].maximum;
    int p=(v-lo)*(size-1)/(hi-lo);
    p=p<0?0:p>=size?size-1:p;
    return invert?size-1-p:p;
}
static int remote_panel;
static unsigned revision;
static int handle(struct wire_event e,unsigned now){
    static int pos[2],held,down,slot,dropped,contact_id,have_xy;
    if(e.type==EV_SYN && e.code==SYN_DROPPED){
        dropped=1;down=held=slot=have_xy=0;return 0;
    }
    if(dropped){if(e.type==EV_SYN&&e.code==SYN_REPORT)dropped=0;return 0;}
    if(e.type==EV_KEY&&e.code==BTN_TOUCH&&(!slots||!contact_id))down=e.value!=0;
    if(e.type==EV_ABS){
        if(e.code==ABS_MT_SLOT)slot=e.value;
        if(mt&&slot!=0)return 0;
        if(mt&&e.code==ABS_MT_TRACKING_ID){down=e.value>=0;contact_id=1;}
        if(e.code==(mt?ABS_MT_POSITION_X:ABS_X)){pos[0]=e.value;have_xy|=1;}
        if(e.code==(mt?ABS_MT_POSITION_Y:ABS_Y)){pos[1]=e.value;have_xy|=2;}
    }
    if(e.type!=EV_SYN||e.code!=SYN_REPORT)return 0;
    if(!down){held=0;return 0;}
    if(held||have_xy!=3)return 0;
    held=1;
    int x=coord(swap,pos[swap],WIDTH,ix),y=coord(!swap,pos[!swap],HEIGHT,iy);
    if(enabled("PEBBLE_DEBUG"))fprintf(stderr,"tap %d,%d\n",x,y);
    if(remote_panel){
        if(revision){
            printf("%u %d %d\n",revision,x,y);
            fflush(stdout);
            revision=0; // one tap per rendered frame
        }
        return 0;
    }
    press(x,y,now);
    return 1;
}
static void sample(void){
    static unsigned long long last_total,last_idle;
    unsigned long long u,n,s,i,w,q,soft,steal=0;
    int cpu=-1,ram=-1,disk=-1;
    FILE *f=fopen("/proc/stat","r");
    if(f){
        if(fscanf(f,"cpu %llu%llu%llu%llu%llu%llu%llu%llu",&u,&n,&s,&i,&w,&q,&soft,&steal)>=7){
            unsigned long long total=u+n+s+i+w+q+soft+steal,idle=i+w;
            if(last_total&&total>last_total&&idle>=last_idle&&idle-last_idle<=total-last_total)
                cpu=100-(idle-last_idle)*100/(total-last_total);
            last_total=total;last_idle=idle;
        }
        fclose(f);
    }
    f=fopen("/proc/meminfo","r");
    if(f){
        char buf[192];unsigned long total=0,avail=0;
        while(fgets(buf,sizeof buf,f)){
            if(sscanf(buf,"MemTotal: %lu",&total)==1)continue;
            if(sscanf(buf,"MemAvailable: %lu",&avail)==1)break;
        }
        if(total&&avail<=total)ram=100-100ULL*avail/total;
        fclose(f);
    }
    struct statvfs v;
    const char *path=getenv("PEBBLE_DISK");
    if(statvfs(path?path:"/",&v)==0&&v.f_blocks&&v.f_bfree<=v.f_blocks)
        disk=100-100ULL*v.f_bfree/v.f_blocks;
    metrics(cpu,ram,disk);
}
static struct in_addr peer;
static int listen_pc(const char *ip){
    struct sockaddr_in bindaddr={.sin_family=AF_INET,.sin_port=htons(38510)};
    if(inet_pton(AF_INET,ip,&peer)!=1){fprintf(stderr,"Invalid PEBBLE_PC IPv4\n");return -1;}
    int fd=socket(AF_INET,SOCK_DGRAM|SOCK_NONBLOCK,0);
    if(fd<0||bind(fd,(struct sockaddr *)&bindaddr,sizeof bindaddr)<0){perror("UDP");return -1;}
    return fd;
}
static void chime(void){
    static unsigned last;
    unsigned now=now_ms();
    const char *tone=getenv("PEBBLE_TONE");
    if(!tone||!*tone||access(tone,R_OK)!=0||(last && now-last<2500))return;
    last=now;
    if(fork()==0){
        execlp("tinyplay","tinyplay",tone,(char *)NULL);
        execlp("aplay","aplay",tone,(char *)NULL);
        _exit(127);
    }
}
static int packet(int fd){
    unsigned char b[T3_SIZE+1];struct sockaddr_in src;socklen_t len=sizeof src;
    ssize_t n=recvfrom(fd,b,sizeof b,0,(struct sockaddr *)&src,&len);
    if(n!=T3_SIZE||src.sin_addr.s_addr!=peer.s_addr)return 0;
    memcpy(frame(),b,T3_SIZE);
    int result=receive(now_ms());
    if(result==2)chime();
    return result>0;
}
// Rich mode uses stdin/stdout over an existing SSH connection. Never UDP.
// Header = T3B1 + big-endian frame number + flags (bit 0 chime, bit 1 heartbeat).
static int read_all(unsigned char *dst,size_t bytes){
    while(bytes && !stopped){
        struct pollfd fd={STDIN_FILENO,POLLIN,0};
        if(poll(&fd,1,5000)<=0)return 0;
        ssize_t n=read(STDIN_FILENO,dst,bytes);
        if(n<=0)return 0;
        dst+=n;bytes-=(size_t)n;
    }
    return bytes==0;
}
static void panel(int input){
    struct pollfd fds[]={{input,POLLIN,0},{STDIN_FILENO,POLLIN,0}};
    unsigned char header[9],row[WIDTH*3];
    while(!stopped){
        int n=poll(fds,2,45000);
        if(n<0 && errno==EINTR)continue;
        if(n<=0||((fds[0].revents|fds[1].revents)&(POLLHUP|POLLERR|POLLNVAL)))break;
        if(fds[0].revents&POLLIN){
            struct wire_event ev[32];
            ssize_t len=read(input,ev,sizeof ev);
            if(len<=0)break;
            for(size_t j=0;j<(size_t)len/sizeof *ev;j++)handle(ev[j],now_ms());
        }
        if(fds[1].revents&POLLIN){
            if(!read_all(header,sizeof header)||memcmp(header,"T3B1",4))break;
            if(header[8]&2)continue;
            unsigned *dst=pixels();
            for(int y=0;y<HEIGHT;y++){
                if(!read_all(row,sizeof row))return;
                for(int x=0;x<WIDTH;x++){
                    unsigned char *p=row+3*x;
                    *dst++=((unsigned)p[0]<<16)|((unsigned)p[1]<<8)|p[2];
                }
            }
            present();
            revision=((unsigned)header[4]<<24)|((unsigned)header[5]<<16)|
                     ((unsigned)header[6]<<8)|header[7];
            if(header[8]&1)chime();
        }
    }
}
int main(int argc,char **argv){
    const char *locale=getenv("PEBBLE_LANG");
    if(!locale||!*locale)locale=getenv("LC_ALL");
    if(!locale||!*locale)locale=getenv("LC_MESSAGES");
    if(!locale||!*locale)locale=getenv("LANG");
    language(locale && *locale && strncmp(locale,"zh",2)!=0);
    remote_panel=argc==2&&!strcmp(argv[1],"--panel");
    if(argc>1&&!remote_panel)return 2;
    int input=find_touch();
    if(input<0){fprintf(stderr,"Touchscreen unavailable. Check PEBBLE_INPUT and permissions.\n");return 1;}
    swap=enabled("PEBBLE_SWAP"); ix=enabled("PEBBLE_FLIP_X"); iy=enabled("PEBBLE_FLIP_Y");
    const char *ip=getenv("PEBBLE_PC");
    int udp=ip&&!remote_panel?listen_pc(ip):-1;
    if((ip&&!remote_panel&&udp<0)||init_video()<0)return 1;
    signal(SIGCHLD,SIG_IGN);signal(SIGINT,stop);signal(SIGTERM,stop);
    if(remote_panel){
        panel(input);
        memset(pixels(),0,WIDTH*HEIGHT*sizeof(unsigned));
        present();
        return 0;
    }
    struct pollfd fds[]={{input,POLLIN,0},{udp,POLLIN,0}};
    unsigned last=now_ms()-2000,refresh=last;
    int dirty=1;
    time_t minute=-1;
    while(!stopped){
        unsigned now=now_ms();
        if(now-last>=2000){sample();last=now;dirty|=ui.page==STATUS;}
        dirty|=expire(now);
        time_t wall=time(NULL);
        if(wall/60!=minute||(ui.stage==RUNNING&&now-refresh>=1000)||dirty){
            struct tm t;localtime_r(&wall,&t);
            draw(now,(t.tm_year+1900)*10000+(t.tm_mon+1)*100+t.tm_mday,t.tm_wday,t.tm_hour,t.tm_min);
            present();refresh=now;minute=wall/60;dirty=0;
        }
        int n=poll(fds,2,100);
        if(n<0){if(errno==EINTR)continue;perror("poll");return 1;}
        if(fds[0].revents&(POLLERR|POLLHUP|POLLNVAL))break;
        if(fds[0].revents&POLLIN){
            struct wire_event ev[32];ssize_t len=read(input,ev,sizeof ev);
            if(len<0&&errno==EAGAIN)continue;
            if(len<=0)break;
            for(size_t j=0;j<(size_t)len/sizeof *ev;j++)dirty|=handle(ev[j],now_ms());
        }
        if(fds[1].revents&POLLIN)dirty|=packet(udp);
    }
    munmap(video,fix.smem_len);close(input);if(udp>=0)close(udp);
    return stopped?0:1;
}
