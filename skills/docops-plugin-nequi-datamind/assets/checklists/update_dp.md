# `update_dp` Checklist

- [ ] `command.type` is `update_dp`
- [ ] `dp_page_alias` is present
- [ ] no raw page path field was added to the plugin payload
- [ ] current page markdown has been read first when the update depends on existing content
- [ ] only changed sections are included in `patch`
- [ ] `patch.outputs` and `patch.dags` use `replace_all`, `append`, `update`, or `delete`
- [ ] `patch.info.sources` is a list of strings, not objects
- [ ] if the architecture image changed, use `patch.assets.arch_diagram`
- [ ] if `additional_info` changes use images, every asset key is declared and referenced by an image
- [ ] `arch_diagram` is not declared in `patch.additional_info.assets`
- [ ] the page likely still contains the managed blocks expected by the patch
