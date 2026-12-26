// A local AppKit frontend for the same C display, using a pipe instead of Wi-Fi.
#import <Cocoa/Cocoa.h>
#import <fcntl.h>
#import <unistd.h>
#import "ui.h"

static unsigned millis(void){return (unsigned)((uint64_t)(NSProcessInfo.processInfo.systemUptime*1000));}
static void render(void){
    time_t t=time(NULL);
    struct tm tm;localtime_r(&t,&tm);
    draw(millis(),(1900+tm.tm_year)*10000+(tm.tm_mon+1)*100+tm.tm_mday,tm.tm_wday,tm.tm_hour,tm.tm_min);
}
@interface PebbleView: NSView <NSWindowDelegate>
@property(strong) NSTask *reader;
@property(strong) NSFileHandle *pipe;
@property(strong) NSSound *tone;
@property int offset;
@end
@implementation PebbleView
-(BOOL)isFlipped{return YES;}
-(void)drawRect:(NSRect)rect{
    (void)rect;
    CGColorSpaceRef space=CGColorSpaceCreateDeviceRGB();
    CGContextRef buf=CGBitmapContextCreate(pixels(),WIDTH,HEIGHT,8,WIDTH*4,space,
            kCGImageAlphaNoneSkipFirst|kCGBitmapByteOrder32Little);
    CGImageRef img=CGBitmapContextCreateImage(buf);
    CGContextRef ctx=NSGraphicsContext.currentContext.CGContext;
    CGContextSaveGState(ctx);
    CGContextTranslateCTM(ctx,0,self.bounds.size.height);
    CGContextScaleCTM(ctx,1,-1);
    CGContextDrawImage(ctx,NSRectToCGRect(self.bounds),img);
    CGContextRestoreGState(ctx);
    CGImageRelease(img);CGContextRelease(buf);CGColorSpaceRelease(space);
}
-(void)updateView{
    for(;;){
        ssize_t got=read(self.pipe.fileDescriptor,frame()+self.offset,T3_SIZE-self.offset);
        if(got<=0)break;
        self.offset+=got;
        if(self.offset==T3_SIZE){
            if(receive(millis())==2)[self.tone play];
            self.offset=0;
        }
    }
    expire(millis());render();[self setNeedsDisplay:YES];
}
-(void)tick:(NSTimer*)timer{(void)timer;[self updateView];}
-(void)mouseDown:(NSEvent*)e{
    NSPoint p=[self convertPoint:e.locationInWindow fromView:nil];
    press(p.x*WIDTH/self.bounds.size.width,p.y*HEIGHT/self.bounds.size.height,millis());
    render();[self setNeedsDisplay:YES];
}
-(void)windowWillClose:(NSNotification*)n{
    (void)n;
    if(self.reader.running)[self.reader terminate];
    [NSApp terminate:nil];
}
@end
int main(int argc,const char **argv){
    @autoreleasepool{
        NSString *locale=NSProcessInfo.processInfo.environment[@"PEBBLE_LANG"];
        if(!locale.length)locale=NSLocale.preferredLanguages.firstObject;
        language(![locale.lowercaseString hasPrefix:@"zh"]);
        if(argc==2 && !strcmp(argv[1],"--check")){
            if(fread(frame(),1,T3_SIZE,stdin)!=T3_SIZE||receive(millis())<0)return 1;
            render();printf("T3 live, working=%d, pending=%d\n",frame()[4],frame()[5]);return 0;
        }
        [NSApplication sharedApplication];
        [NSApp setActivationPolicy:NSApplicationActivationPolicyRegular];
        NSRect size=NSMakeRect(0,0,312,520);
        NSWindow *window=[[NSWindow alloc]initWithContentRect:size
            styleMask:NSWindowStyleMaskTitled|NSWindowStyleMaskClosable|NSWindowStyleMaskMiniaturizable|NSWindowStyleMaskResizable
            backing:NSBackingStoreBuffered defer:NO];
        window.releasedWhenClosed=NO;
        window.contentAspectRatio=NSMakeSize(3,5);
        window.contentMinSize=NSMakeSize(210,350);
        window.title=@"T3 Pebble  ·  T3 Code";
        PebbleView *view=[[PebbleView alloc]initWithFrame:size];
        window.contentView=view;window.delegate=view;
        view.reader=[NSTask new];
        view.reader.executableURL=[NSURL fileURLWithPath:@"/usr/bin/python3"];
        view.reader.arguments=@[@"bridge/t3_pebble.py",@"--pipe"];
        NSPipe *channel=[NSPipe pipe];
        view.reader.standardOutput=channel;
        view.pipe=channel.fileHandleForReading;
        fcntl(view.pipe.fileDescriptor,F_SETFL,O_NONBLOCK);
        view.tone=[[NSSound alloc]initWithContentsOfFile:@"output/bin/notify.wav" byReference:NO];
        NSError *error=nil;
        if(![view.reader launchAndReturnError:&error]){NSLog(@"%@",error);return 1;}
        [NSTimer scheduledTimerWithTimeInterval:.25 target:view selector:@selector(tick:) userInfo:nil repeats:YES];
        [view updateView];[window center];[window makeKeyAndOrderFront:nil];
        [NSApp activateIgnoringOtherApps:YES];
        [NSApp run];
    }
    return 0;
}
