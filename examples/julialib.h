#ifndef JULIALIB_H
#define JULIALIB_H

#ifdef __cplusplus
extern "C" {
#endif

double julia_add(double x, double y);
double julia_multiply(double x, double y);
int julia_factorial(int n);
void julia_hello(void);

#ifdef __cplusplus
}
#endif

#endif
