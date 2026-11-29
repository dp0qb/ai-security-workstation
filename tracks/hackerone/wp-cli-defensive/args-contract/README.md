# WP-CLI native argument parsing: an offline safety-control check

2026-11-29 · PHP 8.4.28 CLI in the existing ordinary-user Dot Linux prefix. WP-CLI v2.12.0 source fixed at 03d30d4138d12b4bffd8b507b82e56e129e0523f.

In separate network/PID namespaces with unchanged UID, only loopback and no external route, the harness invoked `Configurator::parse_args()` with benign, fixed display options. Tested 3 cases per mode, 6/6 PHP assertions passed; exit 0; both stderr files contain zero bytes; combined wall 0.129 s. No WP-CLI command was launched. No project YAML, WordPress, plugins, remote aliases, Composer, target, or credentials were loaded. No extra services; attributable platform usage unknown.

| Case | Default | Strict |
|---|---|---|
| `--color` before command and `--no-color` after | Later value goes to global runtime settings (false) | Earlier value remains runtime true; later value goes into command options (false) |
| A single early `--no-color` | Runtime false | Runtime false |
| Fictional low-impact leading display option, not in specification | Retained as command option | Not retained; the trailing `--format=json` still retained |

**Defensive implication:** strict mode separates namespaces differently; it is not a command or option allowlist. Keep the wrapper’s exact argv and clean-environment checks. The result does not show how a later dispatcher validates options, how output renders, or any vulnerability. [Existing fail-closed invocation review](../safe-invocation/REVIEW.md) and evidence infrastructure are reused. Neither the older CSV nor the Python controls were rerun. Stop this contract subset here; the next useful case needs a different, specific question such as actual command validation in a clean local context without WordPress bootstrap.

Sources: [Configurator.php lines 159–260](https://github.com/wp-cli/wp-cli/blob/03d30d4138d12b4bffd8b507b82e56e129e0523f/php/WP_CLI/Configurator.php#L159-L260), Git blob `47dad255b053ced4ddff1244568ced865d9e786a`, SHA-256 `441b63e7d280caa5aa908fe81597d7d79b72aaa5d0679d73407bc3a4c0cbf467`; [official specification](https://github.com/wp-cli/wp-cli/blob/03d30d4138d12b4bffd8b507b82e56e129e0523f/php/config-spec.php), Git blob `04026d5f33bc612fba79ff408e67df7f717c4937`, SHA-256 `9b7096d89d62132ee09430c360543047ef8095c5f68006344ce25248e0e78434`. Use downloaded public source in a dedicated directory with [the fixed harness](check-args.php), and use the interpreter [restored from locked upstream packages](../dot-php/README.zh-CN.md). Run `bash run-args.sh <verified-prefix> <private-input-directory>`. The loader is not for arbitrary or untrusted source. [Actual output](observed.jsonl).
