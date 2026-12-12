# drruoi-xingchi — CEO cho Claude Code

Bộ skill chuyển thể từ `pocari-xingchi`, dành riêng cho Claude Code CLI và Code tab của Claude Desktop. Giữ mô hình CEO, phòng phân tích, hồ sơ công ty và bàn giao; thay cơ chế Codex bằng Agent/subagent và transcript Claude Code.

## Cài đặt

Sao chép **toàn bộ thư mục `drruoi-xingchi`** vào một trong hai vị trí:

- Riêng project: `<project>/.claude/skills/drruoi-xingchi/`
- Mọi project trên máy: `$HOME/.claude/skills/drruoi-xingchi/`

File cuối cùng phải là `…/.claude/skills/drruoi-xingchi/SKILL.md`, không lồng thêm một cấp trùng tên. Đây là bộ nguồn để sao chép, chưa tự cài vào cấu hình người dùng. Không cần `agents/openai.yaml`, plugin hoặc sửa `settings.json`.

Mở phiên Claude Code có nạp skill, rồi nhập:

```text
/drruoi-xingchi <yêu cầu dự án>
```

Ví dụ:

```text
/drruoi-xingchi Phân tích repo và bổ sung đăng nhập; trình kế hoạch trước khi sửa source.
```

## Thành phần

- [SKILL.md](SKILL.md): quy tắc CEO và quy trình chính.
- [references/operations.md](references/operations.md): vận hành CLI/Desktop, giao việc và bàn giao.
- [references/opencode.md](references/opencode.md): CEO gọi OpenCode với model free được xác minh.
- [references/templates.md](references/templates.md): mẫu hồ sơ, brief và handoff.
- [scripts/count_responses.py](scripts/count_responses.py): đếm message ID assistant trong một transcript Claude Code; không phải bộ đo quota hay hóa đơn.
- [tests/test_count_responses.py](tests/test_count_responses.py): kiểm thử parser bằng dữ liệu tổng hợp, không đọc transcript cá nhân.

## Khác biệt so với bản gốc

- Mặc định phòng ban là subagent trong phiên CEO. Chỉ tạo session Desktop độc lập khi người dùng yêu cầu hoặc đồng ý; không giả định CLI có công cụ tạo chat GUI.
- Dùng `sessionId` và `message.id` của Claude Code thay cho `token_usage_record`/`response_id` của Codex. Mốc 80/90 là quy ước bàn giao nội bộ, **không phải giới hạn Claude**; context compact không đồng nghĩa session mới.
- CLI bàn giao bằng hồ sơ và để người dùng mở phiên mới; không dùng `--resume` để giả vờ reset bộ đếm.
- CEO phải cân nhắc OpenCode model free ở bước phân công và khi bị hạn chế tài nguyên. Không tự chạy model trả phí, không mặc định mọi model `opencode/*` đều miễn phí.
- Không mở rộng quyền tool, tự commit/push/deploy, xóa chat hoặc thay đổi cài đặt máy.

## Kiểm thử helper

Chạy từ thư mục bộ skill, cần Python 3.10+ và chỉ thư viện chuẩn:

```powershell
python -I -B -m unittest discover -s tests -p "test_*.py" -v
```

Hướng dẫn chi tiết về phạm vi đo, exit code và giới hạn nằm trong `references/operations.md`.
