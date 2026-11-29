<?php
declare(strict_types=1);
require $argv[1] . '/wp-load.php';
$title = 'Dot Restore Exercise Draft';
$content = "Synthetic backup recovery attachment.\n";
if ($argv[2] === 'seed') {
    $id = wp_insert_post(['post_title'=>$title, 'post_status'=>'draft', 'post_type'=>'post'], true);
    if (is_wp_error($id) || !$id) { throw new RuntimeException('Could not create fixture draft'); }
    $upload = wp_upload_bits('restore-fixture.txt', null, $content);
    if ($upload['error']) { throw new RuntimeException('Could not create fixture attachment'); }
    $id2 = wp_insert_attachment(['post_title'=>'Dot Restore Exercise Attachment', 'post_mime_type'=>'text/plain',
        'post_status'=>'inherit'], $upload['file'], $id, true);
    if (is_wp_error($id2) || !$id2 || get_attached_file($id2) !== $upload['file']) {
        throw new RuntimeException('Could not save attachment reference');
    }
    echo json_encode(['draft_id'=>$id,'attachment_id'=>$id2], JSON_THROW_ON_ERROR), PHP_EOL;
} elseif ($argv[2] === 'verify') {
    $ids = json_decode(file_get_contents($argv[3]), true, 16, JSON_THROW_ON_ERROR);
    $draft=get_post($ids['draft_id']);
    $attachment=get_post($ids['attachment_id']);
    $file = get_attached_file($ids['attachment_id']);
    $dir = realpath(wp_get_upload_dir()['basedir']);
    $real = $file ? realpath($file) : false;
    $matched = $real && $dir && str_starts_with($real,$dir.DIRECTORY_SEPARATOR) && hash_file('sha256',$real) === hash('sha256',$content);
    echo json_encode(['draft_restored'=>$draft && $draft->post_status==='draft' && $draft->post_title===$title,
        'attachment_relation_restored'=>$attachment && $attachment->post_type==='attachment' && $attachment->post_parent===$ids['draft_id'],
        'attachment_inside_new_upload_root_and_content_matches'=>(bool)$matched],
        JSON_THROW_ON_ERROR), PHP_EOL;
} else {
    throw new RuntimeException('Unsupported test mode');
}
