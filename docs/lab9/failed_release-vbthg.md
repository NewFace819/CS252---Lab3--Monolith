# H1 — Mô phỏng một release lỗi

[Commit cố ý làm test fail](https://github.com/NewFace819/CS252---Lab3--Monolith/commit/fce73ded1cdeaedf94d1018c3e4c95890f6b404f) đặt tên sai trong kỳ vọng của test gọi `GET /hello/Lan`.

| Câu hỏi | Trả lời |
|---|---|
| Job và bước nào fail? | Job `test`, bước **Unit and integration tests** (`pytest -q`). Kết quả tổng là 1 fail và 494 pass. |
| Dòng lỗi chính trong log là gì? | `AssertionError: assert {'message': 'Hello, Lan!'} == {'message': 'Hello, Minh!'}` |
| Job `docker` có chạy không? Vì sao? | GitHub Actions đánh dấu `docker` là **skipped** vì workflow khai báo `needs: test` và job `test` đã fail. |
| Có merge được khi bật bảo vệ nhánh không? | Khi cấu hình yêu cầu status check `test` pass, GitHub sẽ chặn merge ở commit đỏ. Khi ghi lại bài này, quy tắc thấy được cho `main` yêu cầu một approval. |
| Sửa thế nào? | [Commit sửa](https://github.com/NewFace819/CS252---Lab3--Monolith/commit/f2038aaf28fe5f6f4da40b399fecffac15a68c61) đổi kỳ vọng thành `Hello, Lan!`, đúng với tên trong URL. |

## Bằng chứng CI

- [Lượt CI đỏ](https://github.com/NewFace819/CS252---Lab3--Monolith/actions/runs/50293365705)

  ![Job test fail và job docker bị bỏ qua](img/h1-red-vbthg.jpg)

- [Lượt CI sau commit sửa](https://github.com/NewFace819/CS252---Lab3--Monolith/actions/runs/50293679973)

  ![Job test và job docker đều xanh](img/h1-green-vbthg.jpg)
