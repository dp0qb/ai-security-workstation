<?php
// Internal capability regression for synthetic users on the disposable fixture.
declare(strict_types=1);
require $argv[1] . '/wp-load.php';
if ($argv[2] === '--verify-file-mods') {
    $admin = get_user_by('login', 'fixture_administrator');
    if (!$admin) { throw new RuntimeException('Missing fixture administrator'); }
    wp_set_current_user($admin->ID);
    echo json_encode(['install_plugins'=>current_user_can('install_plugins'),
        'update_plugins'=>current_user_can('update_plugins'),
        'manage_options'=>current_user_can('manage_options')], JSON_THROW_ON_ERROR), PHP_EOL;
    exit;
}
$seed = json_decode(file_get_contents($argv[2]), true, 16, JSON_THROW_ON_ERROR);
foreach (['subscriber', 'author', 'editor', 'administrator'] as $role) {
    $id = wp_insert_user([
        'user_login' => 'fixture_' . $role,
        'user_email' => 'fixture_' . $role . '@example.invalid',
        'user_pass' => $seed[$role],
        'role' => $role,
    ]);
    if (is_wp_error($id)) { throw new RuntimeException('Fixture user initialization failed'); }
    $users[$role] = $id;
}
foreach (['publish' => 'Dot Defense Public Fixture', 'draft' => 'Dot Defense Private Draft Fixture'] as $status => $title) {
    $id = wp_insert_post(['post_title'=>$title, 'post_content'=>'Synthetic business content.', 'post_type'=>'post',
        'post_status'=>$status, 'post_author'=>$users['author']], true);
    if (is_wp_error($id) || !$id) { throw new RuntimeException('Fixture content initialization failed'); }
    $posts[$status] = $id;
}
$matrix = [
    'anonymous'     => [false, false, false, false, false],
    'subscriber'    => [true,  false, false, false, false],
    'author'        => [true,  true,  false, false, false],
    'editor'        => [true,  true,  true,  false, false],
    'administrator' => [true,  true,  true,  true,  false],
];
$columns = ['read', 'edit_own_author_draft', 'edit_others_posts', 'manage_options', 'edit_plugins'];
foreach ($matrix as $role => $expected) {
    wp_set_current_user($users[$role] ?? 0);
    $actual = [
        current_user_can('read'),
        current_user_can('edit_post', $posts['draft']),
        current_user_can('edit_others_posts'),
        current_user_can('manage_options'),
        current_user_can('edit_plugins'),
    ];
    $rows[$role] = ['observed'=>array_combine($columns, $actual), 'expected'=>array_combine($columns, $expected), 'pass'=>$actual === $expected];
}
wp_set_current_user(0);
$hooks = [
    'disable_wp_cron' => defined('DISABLE_WP_CRON') && DISABLE_WP_CRON,
    'external_http_block_policy' => (new WP_Http())->block_request('https://example.invalid/'),
    'disable_automatic_updater' => defined('AUTOMATIC_UPDATER_DISABLED') && AUTOMATIC_UPDATER_DISABLED,
    'disable_dashboard_file_edit' => defined('DISALLOW_FILE_EDIT') && DISALLOW_FILE_EDIT,
];
wp_set_current_user($users['administrator']);
$baseline = ['install_plugins'=>current_user_can('install_plugins'),
    'update_plugins'=>current_user_can('update_plugins'),
    'manage_options'=>current_user_can('manage_options')];
echo json_encode(['wordpress_version'=>get_bloginfo('version'), 'php_version'=>PHP_VERSION,
    'file_mods_baseline'=>$baseline, 'rows'=>$rows, 'config'=>$hooks, 'public_post_id'=>$posts['publish']], JSON_THROW_ON_ERROR), PHP_EOL;
