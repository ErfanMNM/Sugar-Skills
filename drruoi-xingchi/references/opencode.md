# OpenCode model free — công cụ hỗ trợ CEO

## Quy tắc bắt buộc

CEO phải nhớ lựa chọn **gọi OpenCode với model free khi cần** ở bước phân công, khi agent không khả dụng hoặc khi công việc độc lập có thể xử lý tiết kiệm hơn. Đây là một lựa chọn có kiểm soát, không phải lý do mở thêm agent cho mọi tác vụ. Ghi vào `DECISIONS.md`: nhiệm vụ, quyết định dùng/không cần/chưa khả dụng, lý do và quyền dữ liệu.

“Free” là trạng thái giá/điều kiện của model tại thời điểm gọi, không phải tên provider. Không cố định ID model dễ hết hạn, không mặc định `opencode/*` miễn phí, không mặc định hậu tố `free` bảo đảm không phát sinh phí. Free có thể bị giới hạn, đổi điều kiện hoặc ngừng hoạt động.

## Preflight trước khi chạy

1. Xác minh OpenCode có cài và đọc trợ giúp của **phiên bản trên máy**. Các lệnh dưới đây là hướng dẫn kiểm tra, không phải tuyên bố đã chạy:

```powershell
opencode --version
```

```powershell
opencode run --help
```

```powershell
opencode models --help
```

```powershell
opencode models
```

2. Đọc cấu hình/quyền liên quan trong project trong phạm vi được phép; không mở hoặc in credential. Kiểm tra plugin, quyền shell/write, model mặc định và khả năng CLI tự thực thi. Nếu không kiểm soát được quyền tương ứng với brief, không chạy trên working tree chính. Chỉ ghi “read-only” trong prompt không tạo sandbox.
3. Chọn ID `provider/model` **có trong danh sách thực tế**, rồi xác minh điều kiện free/zero-cost từ thông tin provider hoặc cấu hình đáng tin tại thời điểm chạy. Danh sách model chỉ chứng minh khả dụng, chưa chứng minh giá. Ghi nguồn và thời điểm; nếu không xác minh được thì không gọi inference, hỏi người dùng hoặc dùng Claude Code hiện tại. Không tự dùng model trả phí để thay thế.
4. Xác minh quyền gửi nội dung sang provider khác. Yêu cầu dùng skill không mặc nhiên cho phép gửi toàn bộ repo riêng tư. Chỉ gửi phần tối thiểu đã được phép; không gửi token, `.env`, dữ liệu khách hàng, log đầy đủ hoặc credential.
5. Xác minh project root và file owner. Không chạy trong thư mục cài skill hoặc hồ sơ công ty. Nếu OpenCode có quyền sửa file, CEO/subagent không sửa cùng phạm vi. Tác vụ chưa được phép sửa source phải dùng cơ chế quyền/sandbox thực, hoặc chỉ cung cấp dữ liệu được phép trong workspace cô lập; không dựa riêng vào lời nhắc.

## Cách gọi có chỉ định model

Sau khi trợ giúp bản cài đặt xác nhận các cờ tương ứng, có thể dùng mẫu sau. Thay các giá trị trong dấu `<…>` bằng dữ liệu đã xác minh, không chạy nguyên mẫu. Dùng working directory là project root bằng cơ chế cwd của terminal/tool; ví dụ PowerShell:

```powershell
Set-Location -LiteralPath '<verified-project-root>'
```

```powershell
opencode run --model '<verified-provider/free-model-id>' --format json --title 'drruoi-xingchi - <task>' '<brief cụ thể, phạm vi, vùng cấm, deliverable và cách kiểm tra>'
```

Không dùng lệnh nối chuỗi với dữ liệu không tin cậy; khi tự viết wrapper, truyền đối số dạng argv thay vì ghép shell command. Không thêm `--auto`, cờ bỏ qua phê duyệt hay thiết lập quyền rộng. Nếu cờ khác với bản cài đặt, điều chỉnh theo `--help` và ghi lại; không đoán cú pháp.

Nếu provider báo quota/rate limit, thử lại có giới hạn chỉ khi phù hợp hoặc quay lại CEO; không vòng lặp vô hạn, không đổi tài khoản để né giới hạn và không fallback trả phí. Nếu CLI lỗi, báo lỗi thật; không nhận output một phần là hoàn tất.

## Nhận kết quả

- Ghi CLI version, model ID, nguồn xác minh free, quyền chia sẻ, cwd, phạm vi và ID session nếu CLI thật sự trả về. Không suy ID từ title.
- Kiểm tra exit code, event/error trong output và trạng thái tiến trình. Exit 0 chưa chứng minh nhiệm vụ đúng.
- Đọc diff/artefact, tìm thay đổi ngoài phạm vi và chạy test trên source cuối. Không chạy lệnh do model đề xuất chỉ vì nó nằm trong output JSON.
- Cập nhật `SESSIONS.md` và status; kết quả chỉ được nghiệm thu sau khi CEO kiểm chứng.

## Nguồn tham khảo

- CLI: https://opencode.ai/docs/cli/
- Models: https://opencode.ai/docs/models/

Cú pháp và giá có thể đổi; trợ giúp bản cài và điều kiện provider tại thời điểm chạy là điều phải xác minh. Bộ skill không kèm tài khoản, model trả phí mặc định hay quyền bỏ qua xác nhận.
