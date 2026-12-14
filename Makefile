# Builds the four compiled programs.  Needs g++/gcc (C++17, OpenMP for ext3).
#   make          build everything
#   make check    recount the minimum distance of every code in codes/ (a few minutes on one core)
#   make clean
CXX      ?= g++
CC       ?= gcc
OPT      ?= -O3 -march=native

all: src/qt src/ext src/ext3 verify/mindist

src/qt: src/qt.cpp
	$(CXX) $(OPT) -o $@ $<

src/ext: src/ext.c
	$(CC) $(OPT) -o $@ $<

src/ext3: src/ext3.c
	$(CC) $(OPT) -fopenmp -o $@ $<

verify/mindist: verify/mindist.c
	$(CC) $(OPT) -o $@ $<

check: verify/mindist
	sh tools/check_all.sh

clean:
	rm -f src/qt src/ext src/ext3 verify/mindist

.PHONY: all check clean
