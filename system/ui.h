#pragma once
#define WIDTH 480
#define HEIGHT 800
enum Page { AGENT, CLOCK, FOCUS, STATUS };
enum Stage { READY, RUNNING, PAUSED, FINISHED };
struct Timer {
    enum Page page;
    enum Stage stage;
    unsigned int mark, left_ms;
    int minutes, count, night, day;
};
extern struct Timer ui;
unsigned int *pixels(void);
void language(int en);
void press(int x, int y, unsigned int ms);
void metrics(int cpu, int ram, int disk);
#define T3_SIZE 42
unsigned char *frame(void);
int receive(unsigned int ms);
int expire(unsigned int ms);
int alerting(void);
int muted(void);
void draw(unsigned int ms, int date, int weekday, int hour, int minute);
