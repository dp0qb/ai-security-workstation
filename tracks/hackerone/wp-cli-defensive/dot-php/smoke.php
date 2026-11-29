<?php
require __DIR__ . '/CSV.php';
$rows = iterator_to_array(new \WP_CLI\Iterators\CSV(__DIR__ . '/fixture.csv'));
if ($rows !== [['foo' => 'baz', 'bar' => 'qux']]) {
    fwrite(STDERR, "ordinary CSV check failed\n");
    exit(1);
}
echo "ordinary_csv_ok\n";
