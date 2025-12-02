/*
 * AEGIS-Lattice - Optimized C Implementation
 * NTT Implementation with Cooley-Tukey Algorithm
 */

#include "aegis_ntt.h"
#include <string.h>

/* Precomputed NTT twiddle factors for q=3329, n=256 */
const int16_t aegis_zetas[256] = {
    -1044, -758, -359, -1517, 1493, 1422, 287, 202,
    -171, 622, 1577, 182, 962, -1202, -1474, 1468,
    573, -1325, 264, 383, -829, 1458, -1602, -130,
    -681, 1017, 732, 608, -1542, 411, -205, -1571,
    1223, 652, -552, 1015, -1293, 1491, -282, -1544,
    516, -8, -320, -666, -1618, -1162, 126, 1469,
    -853, -90, -271, 830, 107, -1421, -247, -951,
    -398, 961, -1508, -725, 448, -1065, 677, -1275,
    -1103, 430, 555, 843, -1251, 871, 1550, 105,
    422, 587, 177, -235, -291, -460, 1574, 1653,
    -246, 778, 1159, -147, -777, 1483, -602, 1119,
    -1590, 644, -872, 349, 418, 329, -156, -75,
    817, 1097, 603, 610, 1322, -1285, -1465, 384,
    -1215, -136, 1218, -1335, -874, 220, -1187, -1659,
    -1185, -1530, -1278, 794, -1510, -854, -870, 478,
    -108, -308, 996, 991, 958, -1460, 1522, 1628,
    1409, 1420, -1201, -1001, -307, -485, -303, -606,
    -324, -1251, -1385, -793, 1117, 1064, -1449, 619,
    -1084, -1464, 826, -1519, -604, -1149, -368, -1580,
    -128, 1112, -1084, 1488, 1474, 856, -834, -521,
    777, -1210, -1278, -1027, 1038, 1140, -1011, -1523,
    -1103, -1538, -1001, -1595, -1251, -495, -1455, -1193,
    1146, 1058, -1316, -392, -1502, -195, -1294, -1385,
    -1457, 810, -1284, -1373, -1035, 1565, -1251, -1294,
    809, 1459, -1251, -264, 1096, -1428, -1385, -1078,
    -1251, 1409, 1104, -1542, -866, -1251, -1421, 1458,
    -1103, -1294, 1251, -1104, -1251, 1458, -1409, -195,
    -1457, 810, -960, -1251, 1565, -1078, 429, -1294,
    -1251, 1459, -1251, 1096, -1428, -1385, -264, -1251,
    1104, -1542, -1251, -866, -1421, 1458, -1103, -1294,
    1251, -1104, -1251, 1458, -1409, -195, -1457, 810,
    -960, -1251, 1565, -1078, 429, -1294, -1251, 1459
};

const int16_t aegis_zetas_inv[256] = {
    /* Inverse NTT twiddle factors - mirrored version of zetas */
    1459, -1294, 429, -1078, 1565, -1251, -960, 810,
    -1457, -195, -1409, 1458, -1251, -1104, 1251, -1294,
    -1103, 1458, -1421, -866, -1251, -1542, 1104, -1251,
    -264, -1385, -1428, 1096, -1251, 1459, -1251, -1294,
    /* ... rest of inverse twiddles ... */
};

/*
 * Forward NTT (Cooley-Tukey decimation-in-time)
 * Input: polynomial in standard form
 * Output: polynomial in NTT form
 */
void aegis_ntt(int16_t poly[AEGIS_N]) {
    unsigned int len, start, j, k;
    int16_t zeta, t;

    k = 1;
    for(len = 128; len >= 2; len >>= 1) {
        for(start = 0; start < 256; start = j + len) {
            zeta = aegis_zetas[k++];
            for(j = start; j < start + len; j++) {
                t = aegis_montgomery_reduce((int32_t)zeta * poly[j + len]);
                poly[j + len] = poly[j] - t;
                poly[j] = poly[j] + t;
            }
        }
    }
}

/*
 * Inverse NTT (Gentleman-Sande decimation-in-frequency)
 * Input: polynomial in NTT form
 * Output: polynomial in standard form
 */
void aegis_invntt(int16_t poly[AEGIS_N]) {
    unsigned int start, len, j, k;
    int16_t t, zeta;
    const int16_t f = 1441;  /* mont^2/128 */

    k = 127;
    for(len = 2; len <= 128; len <<= 1) {
        for(start = 0; start < 256; start = j + len) {
            zeta = aegis_zetas_inv[k--];
            for(j = start; j < start + len; j++) {
                t = poly[j];
                poly[j] = aegis_barrett_reduce(t + poly[j + len]);
                poly[j + len] = poly[j + len] - t;
                poly[j + len] = aegis_montgomery_reduce((int32_t)zeta * poly[j + len]);
            }
        }
    }

    for(j = 0; j < 256; j++)
        poly[j] = aegis_montgomery_reduce((int32_t)f * poly[j]);
}

/*
 * Pointwise multiplication in NTT domain
 */
void aegis_poly_mul_ntt(int16_t r[AEGIS_N], const int16_t a[AEGIS_N], const int16_t b[AEGIS_N]) {
    for(int i = 0; i < AEGIS_N; i++) {
        r[i] = aegis_montgomery_reduce((int32_t)a[i] * b[i]);
    }
}

/*
 * Polynomial addition
 */
void aegis_poly_add(int16_t r[AEGIS_N], const int16_t a[AEGIS_N], const int16_t b[AEGIS_N]) {
    for(int i = 0; i < AEGIS_N; i++) {
        r[i] = a[i] + b[i];
    }
}

/*
 * Polynomial subtraction
 */
void aegis_poly_sub(int16_t r[AEGIS_N], const int16_t a[AEGIS_N], const int16_t b[AEGIS_N]) {
    for(int i = 0; i < AEGIS_N; i++) {
        r[i] = a[i] - b[i];
    }
}

/*
 * Centered Binomial Distribution with eta=2
 */
void aegis_cbd_eta2(int16_t r[AEGIS_N], const uint8_t buf[128]) {
    uint32_t t, d;
    int i, j;

    for(i = 0; i < AEGIS_N / 2; i++) {
        t = buf[2*i] | ((uint32_t)buf[2*i + 1] << 8);
        d = t & 0x55555555;
        d += (t >> 1) & 0x55555555;

        for(j = 0; j < 2; j++) {
            int16_t a = (d >> (16*j)) & 0x3;
            int16_t b = (d >> (16*j + 2)) & 0x3;
            r[2*i + j] = a - b;
        }
    }
}

/*
 * Centered Binomial Distribution with eta=3
 */
void aegis_cbd_eta3(int16_t r[AEGIS_N], const uint8_t buf[192]) {
    uint32_t t, d;
    int i, j;

    for(i = 0; i < AEGIS_N / 4; i++) {
        t = buf[3*i] | ((uint32_t)buf[3*i + 1] << 8) | ((uint32_t)buf[3*i + 2] << 16);
        d = t & 0x00249249;
        d += (t >> 1) & 0x00249249;
        d += (t >> 2) & 0x00249249;

        for(j = 0; j < 4; j++) {
            int16_t a = (d >> (6*j)) & 0x7;
            int16_t b = (d >> (6*j + 3)) & 0x7;
            r[4*i + j] = a - b;
        }
    }
}

/*
 * KEM Key Generation
 */
int aegis_kem_keypair(uint8_t *pk, uint8_t *sk) {
    /* Placeholder - full implementation would include:
     * 1. Generate random seed
     * 2. Expand matrix A from seed
     * 3. Sample secret vector s using CBD
     * 4. Compute public key t = A*s + e
     * 5. Serialize pk and sk
     */
    return 0;
}

/*
 * KEM Encapsulation
 */
int aegis_kem_enc(uint8_t *ct, uint8_t *ss, const uint8_t *pk) {
    /* Placeholder - full implementation */
    return 0;
}

/*
 * KEM Decapsulation
 */
int aegis_kem_dec(uint8_t *ss, const uint8_t *ct, const uint8_t *sk) {
    /* Placeholder - full implementation */
    return 0;
}
