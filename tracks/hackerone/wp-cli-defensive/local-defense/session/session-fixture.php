<?php
declare(strict_types=1);
require $argv[1] . '/wp-load.php';
$action = $argv[2];
if ($action === 'seed') {
    $secrets = json_decode(file_get_contents($argv[3]), true, 8, JSON_THROW_ON_ERROR);
    foreach (['subject', 'control'] as $name) {
        $status = wp_insert_user(['user_login'=>'fixture_'.$name, 'user_pass'=>$secrets[$name],
            'user_email'=>'fixture_'.$name.'@example.invalid', 'role'=>'administrator']);
        if (is_wp_error($status) || !$status) { throw new RuntimeException('Fixture setup failed'); }
    }
    echo json_encode(['seeded'=>true], JSON_THROW_ON_ERROR), PHP_EOL;
    exit;
}
$subject = get_user_by('login', 'fixture_subject');
$actor = get_user_by('login', 'fixture_control');
if (!$subject || !$actor || $subject->ID === $actor->ID) { throw new RuntimeException('Missing fixture identities'); }
wp_set_current_user($actor->ID);
if (!current_user_can('edit_user', $subject->ID)) { throw new RuntimeException('Fixture actor cannot manage subject'); }
$sessions = WP_Session_Tokens::get_instance($subject->ID);
if ($action === 'demote') {
    if (!current_user_can('promote_user', $subject->ID)) { throw new RuntimeException('Fixture actor cannot change subject role'); }
    $subject->set_role('subscriber');
} elseif ($action === 'rotate') {
    $replacement = trim(file_get_contents($argv[3]));
    if (strlen($replacement) < 32) { throw new RuntimeException('Fixture password missing'); }
    wp_set_password($replacement, $subject->ID);
} elseif ($action === 'revoke') {
    $sessions->destroy_all();
} elseif ($action !== 'count') {
    throw new RuntimeException('Unsupported fixture action');
}
echo json_encode(['subject_sessions'=>count($sessions->get_all()),
    'control_sessions'=>count(WP_Session_Tokens::get_instance($actor->ID)->get_all()),
    'subject_role'=>array_values($subject->roles)], JSON_THROW_ON_ERROR), PHP_EOL;
