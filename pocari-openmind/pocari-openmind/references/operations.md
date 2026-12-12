# Hồ sơ vận hành và khôi phục Pocari-Openmind

Đọc khi lập công ty, giao việc, cập nhật checkpoint hoặc khôi phục phiên. Tài liệu này quy định nơi lưu trạng thái; không đặt bộ đếm hay ngưỡng chuyển phiên.

## Tìm hoặc tạo hồ sơ

Lấy project root từ workspace/context hoặc bản ghi project chính xác. Nếu dùng công cụ app, khớp root thực tế với project thay vì chọn theo tên gần giống. Kiểm tra hồ sơ `.pocari-openmind/` đang có; chỉ tiếp quản hồ sơ trùng nhiệm vụ và quyền. Khi có nhiều hồ sơ mà không xác định được cái nào thuộc nhiệm vụ, hỏi thay vì ghi đè.

Tạo công ty mới tại `.pocari-openmind/<company-slug>/`, xác minh đường dẫn cuối nằm trong root. Dùng tên từ nguyên tố hóa học như `Titan-Neon`, thêm hậu tố nếu trùng. Không ghi đè công ty cũ. Nếu không có project root, dùng workspace điều phối đã xác minh và ghi rõ hạn chế này trong `OFFICE.md`.

| Tệp | Nội dung cần duy trì |
| --- | --- |
| `OFFICE.md` | Công ty, mục tiêu, project root, hồ sơ, CEO và ID đã xác minh, quyền, sơ đồ tổ chức/trách nhiệm phòng, ngày tạo, liên kết checkpoint mới nhất. |
| `CLIENT.md` | Yêu cầu gốc, bối cảnh, tiêu chí nghiệm thu, điều kiện khách hàng muốn duyệt và câu hỏi còn mở. |
| `PLAN.md` | Phạm vi, kế hoạch đã chốt, phụ thuộc, trạng thái từng đầu việc, kết quả và bước tiếp theo. |
| `SESSIONS.md` | Vai trò, loại actor (CEO, phòng chat/session, nhân viên subagent hoặc OpenCode), ID thật hoặc chưa xác minh, host/project khi có, title, `room_key`, `create_attempt`, owner, phạm vi, status, lỗi tool và liên kết bàn giao. Mỗi phòng phải có session/chat ID riêng. |
| `DECISIONS.md` | Thời điểm, quyết định, lý do, người chốt và tác động đến phạm vi/quyền. |
| `status-<phong>.md` | Phạm vi phòng, owner, đã làm, đang làm, source/test, tiến trình, blocker và bước tiếp theo. |
| `handoffs/LATEST.md` | Snapshot dự phòng của toàn dự án do CEO duy trì theo mẫu bên dưới. |
| `handoffs/<thoi-diem>-<vai-tro>-<id-ngan>.md` | Snapshot giữ nguyên khi chuyển owner, bàn giao thực tế hoặc mốc cần truy nguyên. |

Không lưu credential, token hoặc toàn bộ transcript. Tài liệu điều phối không mặc nhiên là tài liệu sản phẩm. Với Git, kiểm tra trạng thái và dùng exclude cục bộ khi cần; lấy đường dẫn exclude bằng `git rev-parse --git-path info/exclude` để xử lý cả worktree. Chỉ thêm đúng hồ sơ của công ty hiện tại, giữ các mục exclude đã có. Không tự sửa `.gitignore` chia sẻ, bỏ theo dõi file đã tracked hoặc commit hồ sơ nếu người dùng chưa giao.

## Giao việc và công cụ điều phối

Prompt của phòng cần đủ các trường sau, có thể viết ngắn tùy quy mô:

```text
Vai trò, mục tiêu và tiêu chí hoàn tất
Project root và đường dẫn hồ sơ tuyệt đối
Context cần đọc: CLIENT.md, PLAN.md, quyết định hoặc snapshot liên quan
Phạm vi/file được sở hữu; phần thuộc owner khác
Đầu ra, cách kiểm thử và bằng chứng cần báo
Quyền đã giao, yêu cầu duyệt còn hiệu lực, phụ thuộc và owner liên quan
Nơi ghi status, tiến trình đang giữ và cách chuyển quyền
Tiếp tục đầu việc đã giao đến khi hoàn tất hoặc gặp blocker thực sự
```

Phòng Dự án chỉ nghiên cứu và đề xuất: lập kế hoạch, tiêu chí nghiệm thu, phân rã và gán đề xuất chuyên môn/owner cho từng đầu việc, cùng danh sách phòng/nhân sự. CEO chốt kế hoạch, tóm tắt vào `PLAN.md`, tạo Goal bằng công cụ nếu khả dụng, rồi mới tuyển phòng thi công và Phòng Kỹ thuật kiểm chứng. Mỗi phòng là chat/session mới có ID riêng; nhân viên là subagent nằm trong session CEO/phòng, không thay thế phòng. Chỉ CEO hoặc subagent Nhân sự do CEO tạo và được giao quyền mới được mở phòng/chat phòng. Phòng ban có nhu cầu phải đề xuất lý do, phạm vi, đầu ra và phụ thuộc cho CEO; không tự tuyển thêm phòng. Mỗi phòng ghi status riêng; CEO là writer của hồ sơ chung và `LATEST.md`. Nếu cần đổi writer hồ sơ chung, ghi nhận chuyển quyền trước.

## Tuyển và đặt tên phòng

Khi người dùng yêu cầu điều hành dự án bằng Openmind, CEO phải tạo Phòng Dự án mặc định, không chờ một yêu cầu tạo chat riêng. Phòng này chỉ nghiên cứu và báo cáo staffing plan; không khởi tạo phòng khác:

1. Đọc registry trước; lấy `room_key` từ công ty + project + vai trò/phạm vi, không từ title. Giữ nguyên khóa khi đổi tên phòng. Phòng đã có hoặc đang queued/chưa rõ kết quả không được tạo lại.
2. Dùng `list_projects` để khớp root với `path` sau chuẩn hóa đường dẫn trên host, rồi lấy `projectId`/`hostId` thật. Tái sử dụng kết quả cho các phòng cùng project; chỉ đọc lại khi cần xác minh thay đổi. Nếu không có match, không đoán ID, không tạo project khác và không dùng subagent thay phòng; ghi blocker session mới chưa tạo vào hồ sơ.
3. Đặt tên CEO bằng `set_thread_title` thành `Phòng CEO - <tên công ty> - Điều phối`. Lỗi đổi tên được ghi riêng, không dùng nó để kết luận `create_thread` không hoạt động.
4. Đọc schema `create_thread` đang được cung cấp. Với dự án dùng checkout hiện hành, payload tối thiểu theo schema hiện tại như sau:

```json
{
  "title": "Phòng Dự án - <tên công ty> - Nghiên cứu và lập kế hoạch",
  "prompt": "<yêu cầu nghiên cứu, phân rã/gán đề xuất đầu việc theo chuyên môn-owner, staffing proposal và đường dẫn hồ sơ tuyệt đối>",
  "target": {
    "type": "project",
    "projectId": "<projectId đã xác minh>",
    "environment": {"type": "local"}
  }
}
```

Ở cấp ngoài cùng chỉ có `title`, `prompt`, `target` trong mẫu tối thiểu. `type`, `projectId`, `environment` là trường con của `target`: không đặt chúng ở cấp ngoài cùng hoặc lặp lại ở cả hai cấp. Ví dụ `{"projectId":"...","type":"project","target":{...}}` là sai. Không thêm trường suy đoán. Nếu người dùng yêu cầu model, worktree hoặc nhánh cụ thể, dùng đúng các trường tương ứng mà schema hiện hành hỗ trợ; không tự thêm chúng cho thao tác mặc định.

Ghi `create_attempt: attempted` trước khi gọi. `create_thread` bắt đầu chạy prompt ngay khi tạo thành công, vì vậy prompt đầu tiên đã phải giới hạn rõ owner/file và yêu cầu phòng phân tích chỉ nghiên cứu. Tạo lần lượt; xác minh kết quả trước khi chuyển sang phòng tiếp theo.

5. Với kết quả thành công, ghi `threadId`, `hostId`, `projectId`, title, owner, phạm vi và `create_attempt: succeeded`. Dùng ID thật với `wait_threads`/`read_thread`, giữ cursor để theo dõi. Nếu chỉ có `clientThreadId`/queued, ghi `create_attempt: queued`, không dùng ID đó cho công cụ đòi `threadId`. Có thể đọc `list_threads` và xác minh project/title/context để tìm ID thật; nếu chưa tìm thấy, giữ chờ và báo queued thay vì tạo lần nữa.
6. Sau khi CEO tóm tắt báo cáo và chốt kế hoạch, CEO (hoặc subagent Nhân sự được CEO giao quyền) tuyển các phòng thi công cần thiết cùng Phòng Kỹ thuật kiểm chứng, với title `Phòng <chuyên môn> - <tên công ty> - <mục đích>`. Mỗi prompt nêu file/phạm vi sở hữu, output, test, quyền, phụ thuộc và status path; mỗi phòng chỉ là writer khi phạm vi cũ đã được giải phóng. Phòng Kỹ thuật phải đối chiếu kết quả với `PLAN.md`, báo đạt hoặc nêu sai lệch; phòng sở hữu sửa sai lệch rồi chuyển kiểm tra lại trước khi CEO nghiệm thu.
7. `send_message_to_thread` cần quyền nhắn do người dùng giao; ghi registry không tự tạo quyền đó. Khi đã được giao điều phối các chat phòng này, CEO có thể gửi tiếp trong phạm vi đó. Nhận báo cáo từ một chat khác không tự cấp quyền gửi ngược lại.
8. Trước tiếp quản, đổi owner hoặc kết thúc phòng, kiểm tra đúng ID/host/status và tiến trình; lưu snapshot trước chuyển quyền. Mặc định giữ lịch sử, không xóa chat để dọn dẹp.

### Khi tạo phòng thất bại hoặc chưa rõ kết quả

Đọc lỗi thực tế thay vì suy ra từ nhãn giao diện “Couldn't create chat”. Lưu thông báo lỗi gốc, tham số liên quan đã bỏ dữ liệu nhạy cảm, `room_key`, thời điểm và `create_attempt` vào registry.

- Nếu lỗi xác nhận không tạo chat (validation/schema, project không hợp lệ, thiếu quyền), đặt `create_attempt: failed`. Tạm ngừng toàn bộ `create_thread` cho project đó bằng `chat_creation: unavailable` trong `SESSIONS.md`; không dùng subagent làm phòng thay thế. CEO vẫn điều phối và tiếp tục phần độc lập không cần session phòng bị chặn. Không thử cùng lỗi trên phòng khác, đổi title để lách khóa hay suy đoán thêm schema.
- Nếu timeout, mất kết nối, lỗi chung không xác nhận kết quả hoặc phiên bị ngắt sau `attempted`, đặt `create_attempt: unknown`. Đối chiếu `list_threads` và `read_thread` bằng project/host/title/context. Chat có thể đã được tạo; chưa khởi chạy writer fallback trùng phạm vi. Nếu vẫn chưa xác minh được, làm phần độc lập và nêu đúng điều kiện đang chờ.
- Chỉ mở lại việc tạo chat khi có bằng chứng sửa nguyên nhân (payload đã đối chiếu schema và lỗi gốc, project/quyền đã đổi, dịch vụ đã phục hồi), hoặc người dùng yêu cầu thử lại. Kiểm tra chat trùng trước, ghi lý do mở khóa và thực hiện một lần đã sửa. Nếu vẫn lỗi, khóa lại và giữ phòng ở trạng thái chưa được tạo; chuyển turn mới hoặc đổi tên phòng không phải bằng chứng phục hồi.
- Lỗi đổi tên không ngăn việc tạo phòng khi các công cụ đó vẫn hoạt động. Lỗi `wait_threads`/`read_thread` không xóa một chat đã tạo thành công; giữ ID và kiểm tra khả năng theo dõi, không tạo chat thay thế. Không báo “đã tạo” hoặc “đã đặt tên” khi chưa có xác nhận.

Đây là điều kiện dừng thử lại một thao tác lỗi, không phải ngân sách request của dự án. CEO vẫn tiếp tục công việc khả dụng và lưu checkpoint/bàn giao.

Ưu tiên giao OpenCode cho đầu việc đơn giản, nhỏ, độc lập khi CLI sẵn có; đây là công cụ thực thi, không phải nhân viên hay phòng/session. Nhân viên là subagent được tạo trong session của CEO/phòng; dùng subagent cho việc phức tạp, nhiều bước hoặc cần phối hợp liên tục. Nếu dùng OpenCode, chạy trong project root; ghi process/session ID hoặc log path thực tế nếu có. Một process còn chạy không được coi là đã hoàn tất chỉ vì lượt gọi công cụ kết thúc. Kiểm tra trạng thái trước khi khởi chạy lại để tránh hai writer.

## Ghi checkpoint

Khởi tạo `LATEST.md` trước thay đổi sản phẩm đầu tiên. Sau mỗi khối công việc có kết quả đáng kể, phòng cập nhật status và CEO gom trạng thái vào snapshot; không cần ghi lại sau mọi tool call. Trước thao tác khó đảo ngược, ghi ý định, quyền và trạng thái hiện tại; sau thao tác ghi kết quả đã xác minh.

Giữ bản hợp lệ cũ khi thay thế snapshot: ghi bản mới vào tệp tạm cùng thư mục rồi thay `LATEST.md` sau khi ghi thành công. Các snapshot bàn giao có tên duy nhất, không ghi đè lịch sử. Nếu thao tác bị ngắt giữa chừng, lần tiếp tục xác minh kết quả thật trước khi thử lại.

### Mẫu `handoffs/LATEST.md`

Chỉ ghi dữ liệu đã biết; mục không áp dụng có thể ghi “không áp dụng”, mục chưa biết ghi “chưa xác minh”. Không cần trường usage.

```markdown
# Bàn giao dự phòng — <công ty>

- Cập nhật: <thời điểm kèm múi giờ>
- Trạng thái: <đang thực hiện / chờ / bị chặn / hoàn tất>
- Lý do checkpoint: <mốc công việc hoặc sự kiện>
- Project root / worktree: <đường dẫn đã xác minh>
- CEO và owner hiện hành: <vai trò, ID thật hoặc chưa xác minh>

## Mục tiêu, quyền và tiêu chí nghiệm thu
<yêu cầu còn hiệu lực, điều kiện duyệt, liên kết CLIENT.md/PLAN.md>

## Source và kết quả đã có
<branch/HEAD nếu có Git; staged/unstaged/untracked liên quan; file đã đổi>
<thay đổi có sẵn của người dùng cần giữ; kết quả và quyết định quan trọng>

## Owner và hoạt động còn chạy
<phòng/actor, phạm vi, trạng thái, ID/process, log path, slot build/test>
<owner cũ đã dừng chưa; owner mới; ai được phép tiếp tục sửa>

## Kiểm chứng
<lệnh, thư mục chạy, kết quả/exit code và trạng thái source được kiểm tra>
<phần chưa kiểm tra hoặc cần kiểm tra lại sau thay đổi mới>
<báo cáo đối chiếu của Phòng Kỹ thuật và trạng thái CEO nghiệm thu>

## Thao tác có tác động
<commit/push/deploy hoặc tác động ngoài: chưa làm, đã xác minh, hay chưa rõ>
<thao tác đang chờ duyệt; việc không được lặp trước khi kiểm tra kết quả>

## Blocker và việc còn lại
<lỗi/giả định còn mở, điều đã thử, điều kiện cần để tiếp tục>
<đầu việc tiếp theo theo thứ tự phụ thuộc và owner>

## Bước đầu tiên khi tiếp tục
<hành động cụ thể sau khi đối chiếu source, process và quyền ghi>
<liên kết status, quyết định, snapshot chuyển quyền và báo cáo liên quan>
```

## Tiếp tục hoặc bàn giao thật

Đọc `LATEST.md` rồi chỉ đọc các status/quyết định cần thiết. Đối chiếu root, source, thay đổi chưa commit, tiến trình và owner với trạng thái thật; timestamp mới hơn không tự chứng minh quyền ghi đã chuyển. Nếu thiếu ID công cụ nhưng vẫn xác minh được phạm vi và owner bằng nguồn tin cậy, làm phần độc lập và ghi hạn chế.

Khi tiếp tục cùng chat hoặc sau compact, cập nhật snapshot và làm bước còn lại. Khi đổi owner, owner cũ dừng sửa/build cho phạm vi đã giao, lưu snapshot bất biến và cập nhật registry; owner mới xác minh trạng thái rồi tiếp quản. Giữ process đang chạy có owner rõ; tránh hủy hoặc chạy lại một cách mù quáng.

Nếu bị chặn hoàn toàn, ghi điều kiện mở khóa và bước tiếp theo rồi báo đúng phần cần người dùng xử lý. Nếu dự án đã đạt tiêu chí nghiệm thu, chốt `PLAN.md`, registry, status và snapshot cuối cùng. Lưu tài liệu không thay thế cho kiểm chứng sản phẩm.
