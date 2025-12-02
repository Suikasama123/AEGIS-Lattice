# Makefile for AEGIS-Lattice C Implementation
# Supports compilation with AVX2 optimizations

CC = gcc
CFLAGS = -O3 -Wall -Wextra -march=native -mavx2 -std=c11
LDFLAGS = -shared -fPIC

# Directories
SRC_DIR = .
BUILD_DIR = build
LIB_DIR = lib

# Files
SOURCES = aegis_ntt.c
OBJECTS = $(BUILD_DIR)/aegis_ntt.o
LIBRARY = $(LIB_DIR)/libaegis.so

# Python extension
PYTHON_EXT = ../lattice_crypto/core/aegis_c_ext.so

.PHONY: all clean test install

all: $(LIBRARY) $(PYTHON_EXT)

# Create directories
$(BUILD_DIR):
	mkdir -p $(BUILD_DIR)

$(LIB_DIR):
	mkdir -p $(LIB_DIR)

# Compile C code
$(BUILD_DIR)/aegis_ntt.o: aegis_ntt.c aegis_ntt.h | $(BUILD_DIR)
	$(CC) $(CFLAGS) -c $< -o $@

# Create shared library
$(LIBRARY): $(OBJECTS) | $(LIB_DIR)
	$(CC) $(LDFLAGS) $(OBJECTS) -o $@
	@echo "✓ C library built: $(LIBRARY)"

# Python extension using ctypes (symlink)
$(PYTHON_EXT): $(LIBRARY)
	ln -sf ../../c_implementation/$(LIBRARY) $@
	@echo "✓ Python extension linked"

# Benchmark C implementation
benchmark: $(LIBRARY)
	$(CC) $(CFLAGS) -o $(BUILD_DIR)/benchmark benchmark.c -L$(LIB_DIR) -laegis -lm
	@echo "Running C benchmarks..."
	LD_LIBRARY_PATH=$(LIB_DIR) $(BUILD_DIR)/benchmark

# Test C implementation
test: $(LIBRARY)
	$(CC) $(CFLAGS) -o $(BUILD_DIR)/test_ntt test_ntt.c -L$(LIB_DIR) -laegis
	@echo "Running C tests..."
	LD_LIBRARY_PATH=$(LIB_DIR) $(BUILD_DIR)/test_ntt

# Install to system
install: $(LIBRARY)
	sudo cp $(LIBRARY) /usr/local/lib/
	sudo cp aegis_ntt.h /usr/local/include/
	sudo ldconfig
	@echo "✓ Installed to /usr/local"

# Clean build artifacts
clean:
	rm -rf $(BUILD_DIR) $(LIB_DIR)
	rm -f $(PYTHON_EXT)
	@echo "✓ Cleaned build artifacts"

# Help
help:
	@echo "AEGIS-Lattice C Implementation Makefile"
	@echo ""
	@echo "Targets:"
	@echo "  all        - Build shared library and Python extension"
	@echo "  benchmark  - Compile and run benchmarks"
	@echo "  test       - Compile and run tests"
	@echo "  install    - Install library system-wide"
	@echo "  clean      - Remove build artifacts"
	@echo ""
	@echo "Optimizations:"
	@echo "  -O3        - Maximum compiler optimization"
	@echo "  -mavx2     - AVX2 SIMD instructions"
	@echo "  -march=native - CPU-specific optimizations"
