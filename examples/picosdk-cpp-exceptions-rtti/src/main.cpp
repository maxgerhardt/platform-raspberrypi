/**
 * C++ exceptions and RTTI with the Pico SDK (see platformio.ini).
 */

#include <cstdio>
#include <stdexcept>
#include <string>
#include <typeinfo>
#include <vector>
#include "pico/stdlib.h"

struct Shape {
    virtual ~Shape() = default;
    virtual float area() const = 0;
};

struct Circle : Shape {
    float r;
    explicit Circle(float r) : r(r) {}
    float area() const override { return 3.14159f * r * r; }
};

struct Square : Shape {
    float a;
    explicit Square(float a) : a(a) {}
    float area() const override { return a * a; }
};

#if PICO_CXX_ENABLE_EXCEPTIONS
static float checked_sqrt(float x) {
    if (x < 0) throw std::domain_error("negative value: " + std::to_string((int)x));
    return x; // (not really the square root, the throw is what counts here)
}

static bool test_exceptions() {
    int caught = 0;
    try {
        checked_sqrt(-4);
    } catch (const std::domain_error &e) {
        printf("  caught std::domain_error: %s\n", e.what());
        caught++;
    }
    try {
        std::vector<int> v{1, 2, 3};
        printf("  v.at(10) = %d\n", v.at(10)); // throws std::out_of_range
    } catch (const std::out_of_range &e) {
        printf("  caught std::out_of_range from std::vector::at()\n");
        caught++;
    }
    try {
        throw 42;
    } catch (int i) {
        printf("  caught int %d\n", i);
        caught++;
    }
    return caught == 3;
}
#endif

#if PICO_CXX_ENABLE_RTTI
static bool test_rtti() {
    Circle c(1.0f);
    Square s(2.0f);
    Shape *shapes[] = {&c, &s};
    int circles = 0;
    for (Shape *shape : shapes) {
        printf("  %s with area %.2f\n", typeid(*shape).name(), shape->area());
        if (dynamic_cast<Circle *>(shape)) circles++;
    }
    return circles == 1 && typeid(*shapes[1]) == typeid(Square);
}
#endif

int main() {
    stdio_init_all();
    while (true) {
        bool ok = true;
#if PICO_CXX_ENABLE_EXCEPTIONS
        printf("\nexceptions:\n");
        ok &= test_exceptions();
#else
        printf("\nexceptions are off (PICO_CXX_ENABLE_EXCEPTIONS)\n");
#endif
#if PICO_CXX_ENABLE_RTTI
        printf("RTTI:\n");
        ok &= test_rtti();
#else
        printf("RTTI is off (PICO_CXX_ENABLE_RTTI)\n");
        Square s(3.0f);
        const Shape &shape = s;
        printf("  virtual call without RTTI: area %.2f\n", shape.area());
        ok &= shape.area() == 9.0f;
#endif
        printf("%s\n", ok ? "C++ test passed" : "C++ test FAILED");
        sleep_ms(5000);
    }
}
