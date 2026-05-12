# `create_dp` Checklist

- [ ] `command.type` is `create_dp`
- [ ] `tribe_page_alias` is present
- [ ] `status` is present
- [ ] `platform` is present
- [ ] `page.name`, `service_id`, `github_link`, and `page.info` are present
- [ ] `page.assets.arch_diagram` exists or plugin config already provides a default
- [ ] `outputs` use `schema` in YAML, not `schema_name`
- [ ] if `additional_info.assets` exists, every key is referenced by an image with `asset://key`
- [ ] `arch_diagram` is not declared inside `additional_info.assets`
- [ ] if a user-facing inventory link matters, verify `documentation_path` or `link_strategy`
