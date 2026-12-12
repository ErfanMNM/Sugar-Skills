# Quy trình hồ sơ, phòng chat và rollover

Đọc hướng dẫn này khi tạo công ty/phòng dự án, giao việc cho phòng, hoặc bàn giao một chat theo usage. `SKILL.md` là quy tắc điều hành; phần này hướng dẫn vận hành công cụ và hồ sơ.

## Hồ sơ công ty trong project

Lấy project root từ workspace/session hiện hành hoặc bản ghi project chính xác của ứng dụng. Với Codex app, có thể dùng `list_projects` để ghép project root với project ID; không chọn dự án chỉ vì tên gần giống. Tạo thư mục `.pocari-xingchi/<company-slug>/` bên trong root đó; xác minh đường dẫn cuối cùng vẫn nằm trong root. Không ghi đè công ty cùng tên.

Hồ sơ tối thiểu:

- `OFFICE.md`: tên hư cấu theo cấu trúc nguyên tố, mục tiêu dự án, project root, session CEO, ngày tạo, quyền người dùng và sơ đồ tổ chức với trách nhiệm từng phòng.
- `CLIENT.md`: yêu cầu nguyên gốc, bối cảnh, câu hỏi còn mở, yêu cầu kế hoạch phải được khách duyệt (nếu có), tiêu chí chấp nhận.
- `PLAN.md`: phạm vi, kết quả nghiên cứu, workstream, phụ thuộc, mốc kiểm tra và việc còn lại.
- `SESSIONS.md`: registry CEO và từng phòng ban (mỗi phòng là một chat/session với ID riêng), nhân viên subagent và OpenCode session; ID thật, host/project, owner, phạm vi, count usage gần nhất/nguồn, trạng thái và liên kết handoff.
- `DECISIONS.md`: quyết định, thời điểm, lý do và ai đã chốt.
- `status-<phong>.md` và `handoffs/handoff-<vai-tro>-<thread-id>.md`: status ngắn và snapshot bàn giao theo từng owner khi cần.

Markdown vận hành có thể nằm trong project theo yêu cầu của user nhưng không mặc nhiên là tài liệu sản phẩm. Nếu repo Git, kiểm tra `git status` trước khi dùng `.git/info/exclude`; tránh thêm/commit hồ sơ nếu user không giao. Không ghi nội dung session JSONL gốc, token, credential hoặc toàn bộ transcript vào Git. Ghi tóm tắt và đường dẫn local cần thiết trong hồ sơ.

## Tạo và điều phối chat

Khi gọi Codex app tools:

1. Đọc project list và khớp chính xác project root hiện hành để lấy `projectId`. Tạo chat bằng `create_thread` với `target: {type: "project", projectId: "<ID đã xác minh>", environment: {type: "local"}}`, title và prompt nêu đủ context/quyền. Không tạo projectless chat nếu yêu cầu là chat trong project.
2. Dùng ID thật và host trả về để ghi registry. Việc tạo chat có thể bất đồng bộ; theo dõi bằng `wait_threads`, sau đó dùng `read_thread` để xem kết quả và trang cũ nếu cần. Nếu chat chỉ được queued hoặc chưa có ID sẵn sàng, chưa coi nó là owner hoạt động.
3. Đổi tên CEO bằng `set_thread_title` cho đúng chat hiện hành. Phòng kế thừa vai trò chat khi công cụ tạo ra; dùng title dạng `Phòng <tên> - <công ty> - <mục đích>`.
4. Với chat phòng hiện có, kiểm tra identity/status bằng `list_threads`/`read_thread` trước khi tiếp tục hoặc thay owner. Chỉ gửi tiếp vào đúng chat trong dự án được giao. Với `send_message_to_thread`, chỉ dùng khi yêu cầu hiện hành của user đã ủy quyền tiếp tục công việc chat đó.
5. Xóa chat chỉ khi user yêu cầu đóng/xóa phòng hoặc đã giao rõ quyền dọn dẹp. Trước đó bảo toàn context/handoff, xác minh đúng ID/host và kiểm tra tác động lên chat con. Công cụ xóa là thao tác không thể đảo ngược; tuân theo xác nhận giao diện nếu có. Archive/đánh dấu hoàn tất có thể dùng để lưu lịch sử khi không cần xóa thật.

Mỗi phòng ban bắt buộc là chat/session mới có `threadId` riêng; subagent là nhân viên thuộc session CEO/phòng, không thay thế một phòng. CEO tuyển phòng, trừ subagent Nhân sự do CEO tạo và được giao rõ quyền tuyển dụng. Phòng Dự án nghiên cứu yêu cầu/repo, đề xuất kế hoạch, tiêu chí nghiệm thu, phân rã và gán đề xuất chuyên môn/owner cho từng đầu việc, cùng danh sách phòng/nhân sự cần thiết; không tự mở chat phòng mới và không sửa sản phẩm khi đang lập kế hoạch. Trưởng phòng muốn mở phòng mới phải trình CEO đề xuất có lý do, phạm vi, đầu ra và phụ thuộc. Trưởng phòng có thể tuyển nhân viên subagent trong phạm vi đã giao.

Sau báo cáo Phòng Dự án, CEO tóm tắt mục tiêu/phạm vi/đầu việc/tiêu chí vào `PLAN.md` và tạo Goal bằng công cụ khi có. Sau đó CEO tuyển các phòng thi công theo kế hoạch cùng Phòng Kỹ thuật để kiểm tra độc lập việc tuân thủ kế hoạch. Prompt Phòng Kỹ thuật yêu cầu đối chiếu deliverable, tiêu chí và bằng chứng; báo đạt hoặc sai lệch cụ thể. Khi có sai lệch, phòng sở hữu sửa, Phòng Kỹ thuật kiểm tra lại, rồi CEO nghiệm thu.

Prompt giao cho phòng thi công cần có: phạm vi sở hữu và file, việc không được chạm, Goal/contract chung, output mong muốn, cách test, phụ thuộc/owner khác, quyền, giới hạn usage, nơi ghi status/handoff và điều kiện hoàn tất. Phòng trưởng có thể tuyển nhân viên subagent trong session của phòng. Ưu tiên OpenCode cho việc đơn giản, nhỏ, độc lập khi CLI sẵn có; đây là công cụ hỗ trợ, không phải nhân viên hay phòng. Dùng subagent cho việc phức tạp hoặc cần phối hợp dài. CEO không làm đầu việc sản phẩm; giao tích hợp cho phòng chuyên môn. Có thể chạy song song phạm vi độc lập, nhưng mỗi file chỉ có một writer. Khi chạy OpenCode, đặt working directory tại project root đã xác minh, không để CLI chạy trong thư mục skill/hồ sơ điều phối.

## Đánh số phòng sau bàn giao

Sau lần bàn giao đầu tiên của Xingchi, mọi phòng mới được tuyển trong công ty phải có hậu tố số kế thừa trong title, theo dạng `- Kế thừa 01`, `- Kế thừa 02`, v.v. Tiếp tục từ số lớn nhất đã ghi trong `SESSIONS.md`, kể cả sau các lần bàn giao tiếp theo; không đặt lại về 01. Ghi số này cạnh `room_key`, title, thời điểm tạo và chat ID trong registry, đồng thời đưa số kế tiếp vào handoff để CEO successor tiếp tục đúng chuỗi. Quy tắc này chỉ áp dụng cho phòng được tạo sau bàn giao; không đổi title các phòng cũ.

## Đếm response có usage và bàn giao

Script `../scripts/count_responses.py` chỉ đọc một file JSONL và in một JSON kết quả. Log Codex Desktop thường ở `%USERPROFILE%\.codex\sessions\YYYY\MM\DD\rollout-*.jsonl`. Tìm ứng viên bằng ID chính xác trong tên file, rồi xác minh `session_meta.payload.id` đầu tiên và usage `payload.thread_id`; không chọn file chỉ vì mới nhất. Nếu chưa biết thư mục ngày, dò trong đúng thư mục `sessions`:

```powershell
Get-ChildItem -LiteralPath "$env:USERPROFILE\.codex\sessions" -Recurse -File -Filter "*<exact-thread-id>.jsonl"
python -X utf8 "<skill-directory>\scripts\count_responses.py" "<exact-session-log.jsonl>" "<exact-thread-id>" --limit 90
```

Chỉ dùng đường dẫn log đã ghép với ID chat đích trong `session_meta.payload.id` đầu tiên và `token_usage_record.payload.thread_id`. Chọn đúng chat CEO/phòng; không nhầm root `session_id` với thread ID của phòng hoặc subagent. Nếu JSONL chứa metadata cha sau record đầu, helper vẫn chỉ chấp nhận ID đầu tiên làm chủ log và lọc usage theo thread ID đích. `handoff_required=true` nghĩa count đã vượt 90; `rollover_recommended=true` nghĩa đã đạt 90 nên cần successor trước yêu cầu tiếp theo. `false` chỉ xác nhận số đếm trong log đã chọn và không có record hỏng; `null`/exit code 2 nghĩa count chưa xác minh. Exit code 1 nghĩa file không đọc được. Không dò ngẫu nhiên file gần nhất hoặc đếm chat/agent khác để lấy kết quả “an toàn”.

Lịch kiểm tra: đầu phiên, sau checkpoint lớn, chuẩn bị handoff từ 80; kiểm tra thường xuyên từ ngưỡng đó. Khi count lên 90, lưu checkpoint và tạo successor trước khi nhận yêu cầu mới. Nếu một turn làm count nhảy trên 90, dừng source mutation sau điểm an toàn và ưu tiên handoff ngay. Không thể chặn một response đang chạy giữa chừng; phải kiểm tra lại ngay sau khi nó kết thúc.

Mẫu handoff phải để successor tiếp tục được mà không phụ thuộc transcript:

```text
company/project root, tên office, cơ cấu tổ chức, CEO và mục tiêu/tiêu chí nghiệm thu
quyền đã được user giao và yêu cầu duyệt của khách
session/thread ID cũ, số response usage, log path, thời điểm đo và lý do rollover
project/worktree/branch/HEAD, staged/unstaged/untracked và thay đổi cần giữ
contract/quyết định, file owner, trạng thái từng phòng, slot đang giữ
tiến trình/tool còn chạy, pending approval và thao tác chưa xác minh
test đã chạy: lệnh, kết quả/exit code, log; checkpoint source tương ứng
blocker/rủi ro/giả định, việc chưa làm theo thứ tự phụ thuộc
bước đầu tiên successor cần làm và hoạt động không được lặp lại
trạng thái commit/push/deploy hoặc phát hành, kể cả việc chưa thực hiện
successor thread ID/host, thời điểm, xác nhận tiếp quản nếu có, số kế thừa kế tiếp cho phòng mới
```

Ghi handoff và registry trước khi successor bắt đầu source mutation. Giao successor đọc handoff, tự kiểm tra repo/process/build và xác nhận owner/slot hiện hành. Phiên cũ dừng source/build sau khi chuyển quyền; không bắt đầu lại một phạm vi đã giao.
