#include <stdio.h>
#include "../julialib.h"

int main() {
    printf("Testing Julia library from C:\n");
    printf("================================\n\n");
    
    double sum = julia_add(5.0, 3.0);
    printf("julia_add(5.0, 3.0) = %f\n", sum);
    
    double product = julia_multiply(4.0, 7.0);
    printf("julia_multiply(4.0, 7.0) = %f\n", product);
    
    int fact = julia_factorial(5);
    printf("julia_factorial(5) = %d\n", fact);
    
    printf("\nCalling julia_hello():\n");
    julia_hello();
    
    printf("\nAll tests completed successfully!\n");
    
    return 0;
}
