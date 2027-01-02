#ifndef P65_AUDIO_H
#define P65_AUDIO_H
/* Optional hardware, caller owns packet stream and all six voices.
 * Valid parameters: voice 0..5, hz 0..16000; stereo L+16*R, flags 0..7.
 * Group is 0 or 1. No detection from API family ID. */
#define P65_AUDIO_TONE 1
#define P65_AUDIO_NOISE 2
#define P65_AUDIO_ENVELOPE 4
#define P65_AUDIO_DATA (*(volatile unsigned char*)0xC0F0u)
static void p65_audio_begin(unsigned char op, unsigned char n)
{
    P65_AUDIO_DATA=0x1B; P65_AUDIO_DATA=9; P65_AUDIO_DATA=op; P65_AUDIO_DATA=n;
}
static void p65_audio_all_off(void) { p65_audio_begin(0,0); }
static void p65_audio_master(unsigned char on) {
    p65_audio_begin(5,1); P65_AUDIO_DATA=on ? 1 : 0;
}
static void p65_audio_voice(unsigned char voice, unsigned int hz,
                            unsigned char stereo, unsigned char flags) {
    if (voice>=6 || hz>16000u) return;
    p65_audio_begin(1,5); P65_AUDIO_DATA=voice;
    P65_AUDIO_DATA=(unsigned char)hz; P65_AUDIO_DATA=(unsigned char)(hz>>8);
    P65_AUDIO_DATA=stereo; P65_AUDIO_DATA=flags;
}
static void p65_audio_noise_freq(unsigned char group, unsigned int hz) {
    if (group>1) return;
    p65_audio_begin(2,3); P65_AUDIO_DATA=group;
    P65_AUDIO_DATA=(unsigned char)hz; P65_AUDIO_DATA=(unsigned char)(hz>>8);
}
static void p65_audio_env(unsigned char group, unsigned char shape, unsigned int step) {
    if (group>1) return;
    p65_audio_begin(3,4); P65_AUDIO_DATA=group; P65_AUDIO_DATA=shape;
    P65_AUDIO_DATA=(unsigned char)step; P65_AUDIO_DATA=(unsigned char)(step>>8);
}
static void p65_audio_retrigger(unsigned char group) {
    if (group>1) return;
    p65_audio_begin(4,1); P65_AUDIO_DATA=group;
}
#endif
