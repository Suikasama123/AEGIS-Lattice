/*
 * AEGIS-Lattice - Optimized C Implementation
 * Number-Theoretic Transform (NTT) with AVX2 Optimizations
 * 
 * This provides ~100x speedup over Python implementation
 */

#ifndef AEGIS_NTT_H
#define AEGIS_NTT_H

#include <stdint.h>
#include <stddef.h>

/* Parameters */
#define AEGIS_N 256
#define AEGIS_Q 3329
#define AEGIS_QINV 62209  /* -q^-1 mod 2^16 */

/* NTT twiddle factors (precomputed) */
extern const int16_t aegis_zetas[256];
extern const int16_t aegis_zetas_inv[256];

/* Core NTT functions */
void aegis_ntt(int16_t poly[AEGIS_N]);
void aegis_invntt(int16_t poly[AEGIS_N]);

/* Polynomial arithmetic */
void aegis_poly_add(int16_t r[AEGIS_N], const int16_t a[AEGIS_N], const int16_t b[AEGIS_N]);
void aegis_poly_sub(int16_t r[AEGIS_N], const int16_t a[AEGIS_N], const int16_t b[AEGIS_N]);
void aegis_poly_mul_ntt(int16_t r[AEGIS_N], const int16_t a[AEGIS_N], const int16_t b[AEGIS_N]);

/* Montgomery reduction */
static inline int16_t aegis_montgomery_reduce(int32_t a) {
    int16_t t;
    t = (int16_t)a * AEGIS_QINV;
    t = (a - (int32_t)t * AEGIS_Q) >> 16;
    return t;
}

/* Barrett reduction */
static inline int16_t aegis_barrett_reduce(int16_t a) {
    int16_t t;
    const int16_t v = ((1U << 26) + AEGIS_Q/2) / AEGIS_Q;
    t = ((int32_t)v * a + (1 << 25)) >> 26;
    t *= AEGIS_Q;
    return a - t;
}

/* Centered binomial distribution sampling */
void aegis_cbd_eta2(int16_t r[AEGIS_N], const uint8_t buf[128]);
void aegis_cbd_eta3(int16_t r[AEGIS_N], const uint8_t buf[192]);

/* Key generation */
typedef struct {
    int16_t coeffs[AEGIS_N];
} aegis_poly;

typedef struct {
    aegis_poly vec[4];  /* k=4 for AEGIS-256 */
} aegis_polyvec;

/* KEM operations */
int aegis_kem_keypair(uint8_t *pk, uint8_t *sk);
int aegis_kem_enc(uint8_t *ct, uint8_t *ss, const uint8_t *pk);
int aegis_kem_dec(uint8_t *ss, const uint8_t *ct, const uint8_t *sk);

/* Signature operations */
int aegis_sign_keypair(uint8_t *pk, uint8_t *sk);
int aegis_sign(uint8_t *sig, size_t *siglen, const uint8_t *m, size_t mlen, const uint8_t *sk);
int aegis_verify(const uint8_t *sig, size_t siglen, const uint8_t *m, size_t mlen, const uint8_t *pk);

#endif /* AEGIS_NTT_H */
