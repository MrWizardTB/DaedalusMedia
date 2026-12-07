<?php
declare(strict_types=1);

$products = [
    ['name' => 'Mug', 'price' => 12.5],
    ['name' => 'Poster', 'price' => 20.0],
];

foreach ($products as $p) {
    printf("%s: %.2f\n", $p['name'], $p['price']);
}
