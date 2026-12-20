#include <emscripten.h>
#include "config.h"
#include "src/gifsicle.h"

EMSCRIPTEN_KEEPALIVE
int run_gifsicle(int argc, char *argv[]) {
    return gifsicle_main(argc, argv);
}
