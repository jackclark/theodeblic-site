<?php
// Form handler for the contact and coaching forms.
// The destination address is NOT stored in this repository. It lives in a private
// file one level above the website folder: <home>/.theodeblic-mail.php
//   <?php return ['to' => 'someone@example.com'];

header('Content-Type: application/json; charset=utf-8');
header('Cache-Control: no-store');

function done($ok, $code = 200, $why = '') {
    // Private one-line log (no message content) so failures can be traced.
    $lf = dirname($_SERVER['DOCUMENT_ROOT']) . '/.theodeblic-mail.log';
    @file_put_contents($lf, gmdate('c') . ' ' . ($ok ? 'ok' : 'fail') . ' ' . $code . ' ' . $why . "\n", FILE_APPEND | LOCK_EX);
    http_response_code($code);
    echo json_encode(['ok' => $ok]);
    exit;
}

if (($_SERVER['REQUEST_METHOD'] ?? '') !== 'POST') { http_response_code(405); echo json_encode(['ok' => false]); exit; }

// Only accept posts coming from our own pages.
$origin = $_SERVER['HTTP_ORIGIN'] ?? ($_SERVER['HTTP_REFERER'] ?? '');
$host = strtolower((string) parse_url($origin, PHP_URL_HOST));
if (!preg_match('/(^|\.)theodeblic\.fr$/', $host)) done(false, 403, 'origin ' . $host);

// Spam trap: a hidden field humans never fill in, and a minimum time on the page.
if (trim((string) ($_POST['fax_ref'] ?? '')) !== '') done(true, 200, 'honeypot filled (no email sent)'); // pretend success
if ((int) ($_POST['t'] ?? 0) < 2500) done(false, 400, 'too fast');

// Simple rate limit: 5 messages per hour per visitor.
$ip = $_SERVER['REMOTE_ADDR'] ?? 'x';
$rl = sys_get_temp_dir() . '/tdb_rl_' . md5($ip);
$now = time();
$hits = [];
if (is_file($rl)) {
    foreach (explode("\n", (string) file_get_contents($rl)) as $t) {
        if ((int) $t > $now - 3600) $hits[] = (int) $t;
    }
}
if (count($hits) >= 5) done(false, 429, 'rate limit');
$hits[] = $now;
@file_put_contents($rl, implode("\n", $hits), LOCK_EX);

// Clean the fields. Single-line fields lose line breaks (stops header injection).
function one($k, $max) {
    $v = (string) ($_POST[$k] ?? '');
    $v = preg_replace('/[\r\n\t]+/', ' ', $v);
    return trim(mb_substr($v, 0, $max));
}
function many($k, $max) {
    $v = str_replace("\r", '', (string) ($_POST[$k] ?? ''));
    return trim(mb_substr($v, 0, $max));
}

$form  = (($_POST['form'] ?? '') === 'coaching') ? 'coaching' : 'contact';
$name  = one('name', 100);
$email = one('email', 150);
$msg   = many('message', 4000);
if ($name === '' || !filter_var($email, FILTER_VALIDATE_EMAIL)) done(false, 400, 'invalid name/email');
if ($form === 'contact' && $msg === '') done(false, 400, 'empty message');

$lines = ["Name: $name", "Email: $email"];
if ($form === 'contact') {
    $lines[] = 'Enquiry type: ' . one('topic', 100);
    $subject = 'Website enquiry from ' . $name;
} else {
    $lines[] = 'People: ' . one('people', 10);
    $lines[] = 'Days: ' . one('days', 10);
    $lines[] = 'Preferred dates: ' . one('when', 200);
    $subject = 'Coaching request from ' . $name;
}
$lines[] = 'Site language: ' . ((($_POST['lang'] ?? '') === 'fr') ? 'French' : 'English');
$lines[] = '';
$lines[] = $msg;
$body = implode("\n", $lines) . "\n";

// Private config, kept outside the website folder and outside GitHub.
$cfgFile = dirname($_SERVER['DOCUMENT_ROOT']) . '/.theodeblic-mail.php';
$cfg = is_file($cfgFile) ? include $cfgFile : null;
$to = is_array($cfg) ? ($cfg['to'] ?? '') : '';
if (!filter_var($to, FILTER_VALIDATE_EMAIL)) done(false, 500, 'no destination configured');

$from = 'noreply@theodeblic.fr';
$headers = [
    'From: Théo de Blic website <' . $from . '>',
    'Reply-To: ' . $name . ' <' . $email . '>',
    'MIME-Version: 1.0',
    'Content-Type: text/plain; charset=UTF-8',
    'Content-Transfer-Encoding: 8bit',
];
// Encode names/subject safely for the mail headers.
$headers[0] = 'From: ' . mb_encode_mimeheader('Théo de Blic website', 'UTF-8') . ' <' . $from . '>';
// Display name: encode if it has non-ASCII characters, otherwise quote it so that
// commas or angle brackets in a name cannot be read as extra addresses.
$replyName = preg_match('/[^\x20-\x7e]/', $name)
    ? mb_encode_mimeheader($name, 'UTF-8')
    : '"' . addcslashes($name, '"\\') . '"';
$headers[1] = 'Reply-To: ' . $replyName . ' <' . $email . '>';
$ok = mail($to, mb_encode_mimeheader($subject, 'UTF-8'), $body, implode("\r\n", $headers), '-f' . $from);
done((bool) $ok, $ok ? 200 : 500, $form . ' mail() ' . ($ok ? 'accepted' : 'refused'));
