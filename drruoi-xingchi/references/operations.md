# Vận hành Claude Code và bàn giao phiên

## 1. Chọn cơ chế phòng phù hợp runtime

### Claude Code CLI

- Skill cài ở `.claude/skills/drruoi-xingchi/` hoặc `~/.claude/skills/drruoi-xingchi/`; gọi `/drruoi-xingchi <yêu cầu>`.
- CEO ở phiên hiện hành. Dùng Agent/subagent nếu công cụ có sẵn và tác vụ đủ lớn; trường hợp đơn giản phân tích trực tiếp rồi ghi `analysis-inline`. Agent không đồng nghĩa một chat GUI riêng.
- Không giả định có công cụ tạo/đổi tên/xóa session hay Goal. Không gọi CLI Claude lồng trong chính phiên CEO để giả lập công ty.
- Khi cần rollover: lưu handoff, dừng ở điểm an toàn, để người dùng mở phiên mới rồi gọi skill với đường dẫn handoff. Tiếp tục bằng `--resume` vẫn là phiên cũ; compact chỉ nén context, không reset counter.

### Claude Desktop — Code tab

- Dùng các công cụ session/task thực sự được runtime cung cấp. Quy tắc của ứng dụng về offer, quyền tạo session, worktree và handoff ưu tiên hơn mô hình phòng ban này.
- Mặc định dùng subagent cho phần việc trong cùng yêu cầu; chỉ mở session độc lập theo quyền/yêu cầu và trình tự xác nhận của ứng dụng. Không tự mở cả loạt chat để dựng sơ đồ tổ chức.
- Chỉ ghi tên/ID sau khi công cụ trả về. ID `local_…` của session Desktop có thể không phải `sessionId` trong JSONL; không bỏ prefix rồi coi là cùng ID. Nếu không có ánh xạ đáng tin, counter là `unknown`.
- Worktree phòng ban có source/branch riêng. Trước kiểm thử tích hợp, xác định thay đổi thật sự ở đâu; không tự merge/commit hoặc push nếu chưa có quyền tương ứng.

## 2. Hồ sơ và writer ownership

Xác minh root từ runtime/cwd và workspace; không dùng thư mục cài skill làm project root. Chọn slug ASCII đơn giản, ví dụ `titanium-neon-<timestamp>`, xác minh thư mục đích nằm trong root và chưa tồn tại. Không nối đường dẫn nhận từ dữ liệu không tin cậy nếu chưa kiểm tra containment.

Dùng mẫu trong [templates.md](templates.md). Không lưu token, credential, toàn bộ log hoặc dữ liệu khách hàng không cần thiết. Với Git, đọc trạng thái và cơ chế exclude hiện có; `.git` có thể là file trong worktree, không tự tạo `.git/info/…` theo giả định. Khi được phép sửa exclude cục bộ, lấy đường dẫn bằng `git rev-parse --git-path info/exclude`, giữ nguyên nội dung cũ, chỉ thêm đường dẫn hồ sơ cần thiết. Không sửa `.gitignore` chia sẻ chỉ để giấu hồ sơ.

Mỗi phạm vi một writer, kể cả OpenCode. Brief phải chỉ rõ file, vùng cấm, acceptance và test. Khi thay owner, dừng writer cũ và lưu checkpoint trước. Không tự dừng process không do mình khởi động. Giữ registry đủ rõ để successor nhận biết file đang được người dùng hoặc phòng khác sửa.

## 3. Counter transcript Claude Code

Helper dùng thư viện chuẩn Python 3.10+, đọc duy nhất file được truyền vào, không sửa transcript và không tải dữ liệu lên mạng. Không chạy từ bên trong thư mục dữ liệu tải xuống không tin cậy; dùng `python -I` và truyền đường dẫn bằng đối số.

### Tìm đúng log

Transcript Claude Code thường nằm trong `~/.claude/projects/<encoded-project>/<sessionId>.jsonl`; vị trí có thể thay đổi theo runtime/phiên bản. Tìm trong project đã xác minh bằng **sessionId thật**, không chọn file mới nhất. Log agent con có thể ở thư mục `subagents/`; helper này dành cho main session, không phải parser agent con.

Ví dụ tìm ứng viên trên Windows (thay placeholder, không chạy nguyên mẫu):

```powershell
Get-ChildItem -LiteralPath "$HOME\.claude\projects" -Recurse -File -Filter '<verified-session-id>.jsonl'
```

Xác minh path thuộc đúng project, `sessionId`, main stream và cwd nếu có. Không quét/in nội dung tất cả transcript cá nhân. ID chính xác trong log phải phù hợp ID runtime đã có; một file có ID tự khai không phải chứng minh đáng tin về nguồn gốc nếu chưa xác minh path.

```powershell
python -I -B '<skill-directory>\scripts\count_responses.py' '<verified-log.jsonl>' '<exact-sessionId>' --limit 90
```

### Định nghĩa đo và output

- Chỉ đếm record `type: assistant`, `sessionId` đúng đích, không `isSidechain: true` và không có `agentId`.
- Dedupe theo `message.id`, không theo record `uuid`, số content block, tool call, usage token hay lượt user. Không yêu cầu usage record; không dùng schema Codex.
- Đọc toàn file hiện có. Nếu file chỉ chứa một phần lịch sử, parser không thể chứng minh lịch sử đầy đủ; `count` chỉ phản ánh file đã chọn. Log đang ghi có thể có dòng cuối chưa hoàn chỉnh: kết quả `unknown`, thử lại ở checkpoint an toàn.
- `count_status: known`: định dạng và identity phù hợp trong file, không phát hiện record hỏng; `count` là số ID duy nhất quan sát được.
- `count_status: unknown`: identity thiếu/sai, trộn main session, dòng JSON hỏng hoặc assistant thiếu ID. `count: null`, không được diễn giải là 0.
- `observed_unique_responses` luôn là số đếm quan sát của main target; chỉ được coi là lower bound khi `identity_verified: true`. Có corruption nhưng lower bound đã >= limit thì `handoff_required: true`; nếu chưa đủ bằng chứng thì `null`.
- `handoff_required` dùng **>= limit**, thống nhất tại 90; `false` chỉ khi count known và dưới ngưỡng. Exit 0 = count known; exit 1 = không đọc được log; exit 2 = count unknown/đối số không hợp lệ. Exit 2 vẫn có thể kèm `handoff_required: true` từ lower bound đã đủ.
- Compact không tạo session mới. Fork hoặc chuyển phiên không bảo đảm transcript không có lịch sử kế thừa; nếu schema thay đổi hoặc identity không chắc, dùng `unknown`, không sửa parser để lấy số thấp. Counter không thể thay thế màn hình usage hoặc quota provider.

Kiểm tra lúc bắt đầu và sau checkpoint lớn; từ 80 chuẩn bị hồ sơ, từ 90 bàn giao trước công việc mới. Đây là quy tắc vận hành best-effort, không có daemon/hook ép tự động. Không có log: ghi sổ dự phòng có timestamp; phần trước không biết thì lưu handoff sớm tại checkpoint hiện tại.

## 4. Bàn giao thực tế

1. Lưu mục tiêu, quyền, source checkpoint, quyết định, owner, tiến trình, test, blocker và việc còn lại theo mẫu handoff.
2. Ghi counter/nguồn/thời điểm hoặc `unknown`; không dùng counter CEO cho phòng khác.
3. Chuẩn bị successor bằng cơ chế runtime có quyền dùng; nếu chưa tạo được thì ghi `pending`, báo người dùng mở phiên mới. Không tiếp tục sửa source mới chỉ vì chưa có công cụ tự mở chat.
4. Successor đọc hồ sơ, kiểm tra cwd/worktree/diff/process và tiếp quản phạm vi; chỉ sau xác nhận mới ghi owner mới. Phiên cũ không tiếp tục writer/build đã chuyển.
5. Không xóa phiên cũ hay log để reset usage. Không archive/xóa phòng ngoài quyền người dùng đã giao.

## 5. Bằng chứng nghiệm thu

Ghi lệnh, cwd, thời điểm, exit code/kết quả và source checkpoint thật. Phân biệt unit test parser với thử nghiệm skill trong phiên Claude Code mới, và phân biệt “đã viết hướng dẫn OpenCode” với “đã chạy OpenCode model free”. Không gửi dữ liệu ra provider chỉ để minh họa khi chưa có quyền.

## Tài liệu chuẩn

- Skills: https://code.claude.com/docs/en/skills
- Subagents: https://code.claude.com/docs/en/sub-agents
- Sessions: https://code.claude.com/docs/en/how-claude-code-works

Công cụ có thể khác giữa CLI/Desktop và từng phiên bản; chỉ dùng khả năng thực tế, không mô phỏng tên API Codex.
