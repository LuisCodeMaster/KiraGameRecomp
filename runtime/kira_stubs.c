/* Kira Game Recomp: substitutos sem dependências externas para as partes do Egg of Time que usam FFmpeg e
 * RetroAchievements (libcurl), compilados no lugar de movie.c, music.c, sound_mod.c e cheevos.c quando a opção
 * KIRA_EXTRAS do CMake está desligada (o padrão). Sem eles: nada de cutscenes em vídeo, músicas e sons
 * substituídos por arquivos, nem RetroAchievements; o som do próprio jogo continua (spu.c, snd.c). */
#include <math.h>

#include "cheevos.h"
#include "movie.h"
#include "rt.h"
#include "sound.h"

/* ---- movie.c ---- */
int movie_draw(SDL_Renderer *ren) { (void)ren; return 0; }
void rt_movie_play(CPU *cpu) { (void)cpu; }
void rt_movie_play_scene(CPU *cpu) { (void)cpu; }

/* ---- music.c ---- */
int music_loop_check(const char *seq, struct SteamTrack *t, int64_t *landed) { (void)seq, (void)t, (void)landed; return 0; }
void music_identify_check(int *by_samples, int *by_number, int *wrong) { *by_samples = *by_number = *wrong = 0; }
double music_open_cost(const char *seq, struct SteamTrack *t) { (void)seq, (void)t; return 0; }
float music_track_loudness(const char *seq, struct SteamTrack *t) { (void)seq, (void)t; return NAN; }
void music_prepare(int pno, uint32_t seq_data, uint32_t bank) { (void)pno, (void)seq_data, (void)bank; }
void music_stop(int pno) { (void)pno; }
void music_reset(void) {}
void music_end(int pno) { (void)pno; }
int music_replaced(int pno) { (void)pno; return 0; }
int music_is_bgm(int pno) { (void)pno; return 0; }
void music_player(int pno, int running, int db) { (void)pno, (void)running, (void)db; }
void music_mix(float *out, uint32_t frames, int speed, int effect_speed, int effects_muted) {
    (void)out, (void)frames, (void)speed, (void)effect_speed, (void)effects_muted;
}

/* The loudest 50 ms of a stereo buffer, in dB (as in music.c; sound_dump.c uses it). */
float sound_loudness(const float *stereo, uint32_t frames) {
    const uint32_t window = SPU_RATE / 20;
    double sum = 0, best = 0;
    for (uint32_t i = 0; i < frames; i++) {
        sum += ((double)stereo[2 * i] * stereo[2 * i] + (double)stereo[2 * i + 1] * stereo[2 * i + 1]) / 2;
        if (i >= window) {
            uint32_t o = i - window;
            sum -= ((double)stereo[2 * o] * stereo[2 * o] + (double)stereo[2 * o + 1] * stereo[2 * o + 1]) / 2;
        }
        if (i + 1 >= SDL_min(window, frames)) best = SDL_max(best, sum / SDL_min(window, frames));
    }
    return best > 1e-10 ? (float)(10.0 * SDL_log10(best)) : NAN;
}

/* ---- sound_mod.c ---- */
int sound_mod_identify_arc(uint32_t addr) { (void)addr; return -1; }
int sound_mod_arc_has_files(int arc) { (void)arc; return 0; }
int sound_mod_sample(uint32_t arc, int index, double rate, uint32_t samples, uint32_t loop_start, int loops,
                     double *mod_rate) {
    (void)arc, (void)index, (void)rate, (void)samples, (void)loop_start, (void)loops, (void)mod_rate;
    return 0; /* 0: sem substituição (snd.c guarda o id + 1); -1 fazia cada nota procurar um mod que não existe */
}
const int16_t *sound_mod_data(int mod, uint32_t *len, int32_t *loop) { (void)mod, (void)len, (void)loop; return NULL; }

/* ---- cheevos.c ---- */
void cheevos_init(void) {}
void cheevos_frame(void) {}
void cheevos_reset(void) {}
void cheevos_poll(void) {}
int cheevos_state(void) { return CHEEVOS_LOGGED_OUT; }
const char *cheevos_user(void) { return ""; }
void cheevos_login(const char *user, const char *password) { (void)user, (void)password; }
void cheevos_logout(void) {}
int cheevos_list(const CheevosItem **items) { *items = NULL; return 0; }
const uint32_t *cheevos_badge(const char *image_url) { (void)image_url; return NULL; }
