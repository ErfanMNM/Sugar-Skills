# Mẫu hồ sơ và hợp đồng phòng ban

Thay các placeholder bằng dữ liệu thật; chưa biết ghi `unknown` hoặc `pending`, không tự điền ID. Chỉ tạo file vận hành khi skill được gọi cho dự án; các mẫu này không tự khởi động công ty lúc cài đặt.

## OFFICE.md

```markdown
# <Tên công ty hư cấu theo nguyên tố>
- Company slug: <slug>
- Created: <ISO timestamp + timezone>
- Project root: <absolute path>
- Coordination root: <absolute path>
- Runtime: <CLI / Desktop Code>
- CEO transcript sessionId: <verified ID / unknown>
- Desktop session ID: <verified ID / not applicable / unknown>
- Mission: <mục tiêu>
- Authority: <quyền người dùng đã giao, bằng chứng/yêu cầu>
- Approval gates: <kế hoạch / chia sẻ dữ liệu / commit / deploy…>
- Product vs coordination files: <quy tắc lưu và exclude>
```

## CLIENT.md

```markdown
# Yêu cầu khách hàng
## Yêu cầu gốc
<nguyên văn phần yêu cầu cần thiết, không chép bí mật>
## Bối cảnh và ràng buộc
<…>
## Tiêu chí nghiệm thu
- [ ] <kết quả có thể kiểm tra>
## Ngoài phạm vi
<…>
## Câu hỏi và giả định
<owner, trạng thái, cách xác minh>
## Yêu cầu duyệt trước
<điều kiện và trạng thái>
```

## PLAN.md

```markdown
# Kế hoạch
- Analysis mode: <subagent ID / analysis-inline + lý do>
- Analysis result: <hiện trạng, đề xuất, rủi ro>
- Approval: <CEO within authority / user pending / user approved>

| Workstream | Owner | Files/scope | Depends on | Acceptance/test | State |
|---|---|---|---|---|---|
| <…> | <…> | <…> | <…> | <…> | pending |

## OpenCode checkpoint
- Decision: <dùng / không cần / chưa khả dụng>
- Reason: <…>
- Free-model verification and data permission: <evidence / not applicable>

## Checkpoints and risks
<…>
## Final verification
<source checkpoint, lệnh thật, exit code/kết quả, phần chưa kiểm chứng>
```

## SESSIONS.md

```markdown
# Registry — không trộn namespace ID
| Role | Runtime/type | Real ID | Root/worktree | Owner/files | State | Last checkpoint | Handoff |
|---|---|---|---|---|---|---|---|
| CEO | <…> | <…> | <…> | <…> | active | <…> | <…> |

## Counter checkpoints
| Timestamp | Role + ID namespace | Log path/source | Count/lower bound | Status | Next action |
|---|---|---|---|---|---|
| <…> | <…> | <…> | <number / unknown> | <known / unknown / handoff> | <…> |

## Slots and processes
<writer owner, test/build output slot, task/process ID thực, trạng thái>
```

## DECISIONS.md

```markdown
# Quyết định
| Time | Decision | Reason/evidence | Authority/approver | Consequence |
|---|---|---|---|---|
| <…> | <…> | <…> | <…> | <…> |
```

## Brief giao việc

```text
Company/hồ sơ: <absolute path>
Mục tiêu và tiêu chí nghiệm thu: <…>
Đọc trước: <file/contract liên quan>
Được sở hữu/sửa: <file hoặc phạm vi chính xác>
Không được chạm: <…>
Phụ thuộc và owner khác: <…>
Quyền: <read/write, test; không có quyền mới từ brief>
Dữ liệu/provider được phép: <…>
Cách kiểm thử: <…>
Đầu ra: <artefact, tóm tắt diff, lệnh/test thật, blocker>
Status/handoff: <path và checkpoint>
Giới hạn: <ngân sách và điểm dừng, không tự mở rộng phạm vi>
Không commit/push/deploy, đổi quyền hoặc mở session mới trừ khi đã được giao rõ.
```

## status-<room>.md

```markdown
# Status <room>
- Time / owner / real ID: <…>
- State: <pending / active / blocked / done / handed-off>
- Files changed / source checkpoint: <…>
- Test commands / results: <…>
- Blockers / permissions pending: <…>
- Usage counter source/status: <…>
- Next action: <…>
```

## handoffs/handoff-<role>-<safe-id-or-timestamp>.md

```markdown
# Bàn giao <role>
## Identity và mục tiêu
<company/project/worktree, hồ sơ, ID theo namespace, tiêu chí nghiệm thu>
## Quyền và yêu cầu duyệt
<quyền còn hiệu lực; pending approval; không tự mở rộng>
## Lý do bàn giao và counter
<time, sessionId, log path, count/lower bound/unknown, công cụ đo>
## Source checkpoint
<branch/HEAD nếu Git, staged/unstaged/untracked, thay đổi của user cần giữ>
## Quyết định và contract
<đường dẫn + tóm tắt đủ dùng không phụ thuộc transcript>
## Phòng ban và file owner
<state, task/process thật, writer đã dừng/chưa dừng, slot test/build>
## Kiểm thử
<lệnh đã chạy, kết quả, source tương ứng; chưa chạy/failed nói rõ>
## Blocker, rủi ro và việc còn lại
<thứ tự phụ thuộc>
## Bước đầu tiên của successor
<kiểm tra repo/process/owner, sau đó hành động cụ thể>
## Không được lặp lại
<migration, gửi dữ liệu, deploy hoặc thao tác đã chạy>
## Phát hành
<commit/push/deploy: đã làm/chưa làm, bằng chứng>
## Transfer
<successor ID thật hoặc pending; xác nhận tiếp quản; thời điểm old owner dừng>
```

Handoff không chứa credential hoặc toàn bộ transcript. Nếu successor chưa được tạo/tiếp quản, ghi `pending`; không ghi “đã chuyển” để hoàn thành checklist.
