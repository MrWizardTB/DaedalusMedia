#include <iostream>
#include <vector>

struct Particle { float x, v; };

int main() {
    std::vector<Particle> ps{{0, 1.5f}, {2, -0.5f}};
    for (auto& p : ps) p.x += p.v;
    for (const auto& p : ps) std::cout << p.x << ' ';
    std::cout << '\n';
}
