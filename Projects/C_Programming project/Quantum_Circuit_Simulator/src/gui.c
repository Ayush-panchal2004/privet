#include <SDL2/SDL.h>
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include "gui.h"

#define WINDOW_WIDTH 800
#define WINDOW_HEIGHT 600
#define BAR_WIDTH 40
#define BAR_SPACING 10
#define MAX_BAR_HEIGHT (WINDOW_HEIGHT - 100)

typedef struct {
    int index;
    double probability;
} StateProb;

int compare_prob(const void *a, const void *b) {
    StateProb *pa = (StateProb *)a;
    StateProb *pb = (StateProb *)b;
    return (pb->probability > pa->probability) - (pb->probability < pa->probability);
}

void draw_histogram(QuantumState *qs, int top_n) {
    if (SDL_Init(SDL_INIT_VIDEO) < 0) {
        fprintf(stderr, "SDL Error: %s\n", SDL_GetError());
        return;
    }

    SDL_Window *window = SDL_CreateWindow(
        "Quantum State Histogram",
        SDL_WINDOWPOS_CENTERED, SDL_WINDOWPOS_CENTERED,
        WINDOW_WIDTH, WINDOW_HEIGHT,
        SDL_WINDOW_SHOWN
    );

    if (!window) {
        fprintf(stderr, "Window Error: %s\n", SDL_GetError());
        SDL_Quit();
        return;
    }

    SDL_Renderer *renderer = SDL_CreateRenderer(window, -1, 0);

    // Extract probabilities
    int total_states = 1 << qs->num_qubits;
    StateProb *states = malloc(sizeof(StateProb) * total_states);
    for (int i = 0; i < total_states; i++) {
        double prob = cabs(qs->amplitudes[i]) * cabs(qs->amplitudes[i]);
        states[i].index = i;
        states[i].probability = prob;
    }

    qsort(states, total_states, sizeof(StateProb), compare_prob);

    SDL_SetRenderDrawColor(renderer, 255, 255, 255, 255); // white background
    SDL_RenderClear(renderer);

    for (int i = 0; i < top_n && i < total_states; i++) {
        int bar_height = (int)(states[i].probability * MAX_BAR_HEIGHT);
        int x = 50 + i * (BAR_WIDTH + BAR_SPACING);
        int y = WINDOW_HEIGHT - bar_height - 50;

        SDL_SetRenderDrawColor(renderer, 100, 149, 237, 255); // blue bars
        SDL_Rect bar = {x, y, BAR_WIDTH, bar_height};
        SDL_RenderFillRect(renderer, &bar);
    }

    SDL_RenderPresent(renderer);

    // Wait before closing
    SDL_Event e;
    int quit = 0;
    while (!quit) {
        while (SDL_PollEvent(&e)) {
            if (e.type == SDL_QUIT || (e.type == SDL_KEYDOWN && e.key.keysym.sym == SDLK_ESCAPE)) {
                quit = 1;
                break;
            }
        }
    }

    free(states);
    SDL_DestroyRenderer(renderer);
    SDL_DestroyWindow(window);
    SDL_Quit();
}
