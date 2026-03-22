#include <stdio.h>
#include <stdlib.h>
#include <string.h>

// Unsafe C Module
// Demonstrates raw pointers, malloc/free, and global mutable state

int global_counter = 0;

void process_data(int* data, size_t len) {
    for (size_t i = 0; i < len; i++) {
        data[i] = data[i] * 2;
        global_counter++;
    }
}

int main() {
    size_t size = 5;
    int* buffer = (int*)malloc(size * sizeof(int));
    if (!buffer) return 1;

    for (size_t i = 0; i < size; i++) {
        buffer[i] = i + 1;
    }

    process_data(buffer, size);

    for (size_t i = 0; i < size; i++) {
        printf("%d ", buffer[i]);
    }
    printf("\nGlobal ops: %d\n", global_counter);

    free(buffer);
    return 0;
}
