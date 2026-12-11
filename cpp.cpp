
#include <SFML/Graphics.hpp>
#include <vector>
#include <cstdlib>
#include <ctime>
#include <sstream>

using namespace sf;
using namespace std;

int main() {
    srand(static_cast<unsigned>(time(nullptr)));

    RenderWindow window(
        VideoMode(800, 600),
        "SPACE SHOOTER GAME"
    );

    window.setFramerateLimit(60);

    // Player spaceship
    RectangleShape player(Vector2f(50, 40));
    player.setFillColor(Color::Cyan);
    player.setPosition(375, 520);

    // Bullets
    vector<RectangleShape> bullets;

    // Enemies
    vector<RectangleShape> enemies;

    // Score
    int score = 0;
    int lives = 3;

    Clock clock;
    Clock enemyClock;
    Clock shootClock;

    Font font;
    bool fontLoaded = font.loadFromFile("arial.ttf");

    Text scoreText;
    if (fontLoaded) {
        scoreText.setFont(font);
        scoreText.setCharacterSize(22);
        scoreText.setFillColor(Color::White);
        scoreText.setPosition(10, 10);
    }

    bool gameOver = false;

    while (window.isOpen()) {
        Event event;

        while (window.pollEvent(event)) {
            if (event.type == Event::Closed)
                window.close();
        }

        float deltaTime = clock.restart().asSeconds();

        if (!gameOver) {

            // Player movement
            if (Keyboard::isKeyPressed(Keyboard::Left) &&
                player.getPosition().x > 0) {
                player.move(-350 * deltaTime, 0);
            }

            if (Keyboard::isKeyPressed(Keyboard::Right) &&
                player.getPosition().x < 750) {
                player.move(350 * deltaTime, 0);
            }

            // Shoot bullets using SPACE
            if (Keyboard::isKeyPressed(Keyboard::Space) &&
                shootClock.getElapsedTime().asMilliseconds() > 250) {

                RectangleShape bullet(Vector2f(6, 15));
                bullet.setFillColor(Color::Yellow);

                bullet.setPosition(
                    player.getPosition().x + 22,
                    player.getPosition().y - 15
                );

                bullets.push_back(bullet);
                shootClock.restart();
            }

            // Create enemies
            if (enemyClock.getElapsedTime().asSeconds() > 1) {

                RectangleShape enemy(Vector2f(40, 35));
                enemy.setFillColor(Color::Red);

                enemy.setPosition(
                    rand() % 760,
                    0
                );

                enemies.push_back(enemy);
                enemyClock.restart();
            }

            // Move bullets
            for (auto &bullet : bullets) {
                bullet.move(0, -500 * deltaTime);
            }

            // Move enemies
            for (auto &enemy : enemies) {
                enemy.move(0, 150 * deltaTime);
            }

            // Bullet and enemy collision
            for (int i = 0; i < bullets.size(); i++) {
                for (int j = 0; j < enemies.size(); j++) {

                    if (bullets[i].getGlobalBounds().intersects(
                        enemies[j].getGlobalBounds())) {

                        bullets.erase(bullets.begin() + i);
                        enemies.erase(enemies.begin() + j);

                        score += 10;
                        i--;
                        break;
                    }
                }
            }

            // Remove bullets outside screen
            for (int i = 0; i < bullets.size(); i++) {
                if (bullets[i].getPosition().y < 0) {
                    bullets.erase(bullets.begin() + i);
                    i--;
                }
            }

            // Enemies reaching the bottom
            for (int i = 0; i < enemies.size(); i++) {
                if (enemies[i].getPosition().y > 600) {
                    enemies.erase(enemies.begin() + i);
                    lives--;
                    i--;

                    if (lives <= 0)
                        gameOver = true;
                }
            }

            // Update score
            if (fontLoaded) {
                stringstream ss;
                ss << "Score: " << score
                   << "    Lives: " << lives;
                scoreText.setString(ss.str());
            }
        }

        // Draw everything
        window.clear(Color(5, 5, 30));

        // Draw player
        window.draw(player);

        // Draw bullets
        for (auto &bullet : bullets)
            window.draw(bullet);

        // Draw enemies
        for (auto &enemy : enemies)
            window.draw(enemy);

        if (fontLoaded)
            window.draw(scoreText);

        // Game over screen
        if (gameOver && fontLoaded) {
            Text message;
            message.setFont(font);
            message.setString("GAME OVER!");
            message.setCharacterSize(50);
            message.setFillColor(Color::Red);
            message.setPosition(250, 250);

            window.draw(message);
        }

        window.display();
    }

    return 0;
}



