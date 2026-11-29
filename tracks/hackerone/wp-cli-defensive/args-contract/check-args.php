<?php
require __DIR__ . '/Configurator.php';
$strict = getenv('WP_CLI_STRICT_ARGS_MODE') === '1';
$c = new WP_CLI\Configurator(__DIR__ . '/config-spec.php');
$checks = [
 'late-output-flag' => [
   ['--color', 'cli', 'version', '--no-color', '--format=json'],
   $strict ? [['cli','version'],['color'=>false,'format'=>'json'],['color'=>true]]
           : [['cli','version'],['format'=>'json'],['color'=>false]]
 ],
 'early-negation' => [
   ['--no-color', 'cli', 'version', '--format=json'],
   [['cli','version'],['format'=>'json'],['color'=>false]]
 ],
 'synthetic-unrecognized-leading-option' => [
   ['--display-mode=summary','cli','version','--format=json'],
   $strict ? [['cli','version'],['format'=>'json'],[]]
           : [['cli','version'],['display-mode'=>'summary','format'=>'json'],[]]
 ],
];
foreach ($checks as $case => [$args,$expected]) {
  $actual = $c->parse_args($args);
  if ($actual !== $expected) {
    fwrite(STDERR, $case.': expected '.json_encode($expected).'; got '.json_encode($actual).PHP_EOL);
    exit(1);
  }
  echo json_encode(['mode'=>$strict?'strict':'default','case'=>$case,'positional'=>$actual[0],
    'command_options'=>$actual[1],'runtime_options'=>$actual[2]],JSON_UNESCAPED_SLASHES),PHP_EOL;
}
