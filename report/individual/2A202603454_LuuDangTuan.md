# Day26 · Phát hành trợ lý phân loại ticket LogiX-VN

Lưu Đăng Tuấn · MSSV `2A202603454` · Windows, Python 3.11.0. Tên và mã lấy từ repo cá nhân. [Repository](https://github.com/kegacua/K5-Track2-DAY26-LuuDangTuan-2A202603454-LLMOps-AgentOps-Release-Observability)

Kết thúc diễn tập, nhãn production trỏ tới **v2** (`sha256:61c51a03bed3eda4`). Trong 20 ticket của bộ chính, v2 chuyển cấp đúng 18 trường hợp, so với 11 ở v1. Hotfix đổi tên tham số tra cứu đơn khiến cả 6 lượt gọi tool thất bại. [Trạng thái cuối](../../submission/evidence/cp5-status.txt)

## CP0 và CP1 · Môi trường và trace ADK

Bộ chính có version `ds-3b9eeddf01`. MSSV khởi tạo phép chọn mẫu, còn ID ticket quyết định các số giả ngẫu nhiên của mock. Vì vậy cùng MSSV, bundle và dataset sẽ tái tạo được các metric. MSSV cũng xác định biến thể hotfix cho diễn tập. [Baseline](../../submission/reports/eval-v1-417e8368.json)

`hello_agent` được hướng dẫn gọi `say_hello`. Example 2 gắn tên `hello-agent-request`, hai tag `google-adk`, `cookbook` và metadata `example=named-trace`. Vòng lặp `async for` tiêu thụ sự kiện trong phạm vi `propagate_attributes`. Task đang thực thi giữ context OTel đó khi tạo span. Lối chạy đồng bộ của runner dùng luồng riêng nên các thuộc tính phụ thuộc vào việc context có được truyền sang luồng chạy hay không.

Trong pipeline, researcher ghi hai dữ kiện vào session state tại `findings`, writer đọc `{findings}` để tóm tắt. Example 4 dùng cùng một trace ID cho span `adk-request` và score số `user-feedback=1`. Chạy thành công cả bốn ví dụ với ADK 2.16.1. Bảng dưới dùng trace ID từ lần chạy hoàn tất. Score được kiểm tra lại bằng API Langfuse và ảnh giao diện. [Log lần chạy](../../submission/evidence/cp1-adk.txt) · [Mã CP1](../../src/part1_adk_tracing.py)


| Ví dụ | Trace ID | Quan sát trên Langfuse |
|---|---|---|
| Tool | `a7649741e49941c3a809bba358da4933` | Span `say_hello` nằm giữa hai lượt gọi LLM. [Ảnh](../../submission/evidence/cp1-trace-example1.png) |
| Named trace | `7fef07f3400529d683dd5774294892f4` | `hello-agent-request` mang hai tag và metadata `example=named-trace`. [Ảnh](../../submission/evidence/cp1-trace-named.png) |
| Pipeline | `c9cf3ac12d3a552dc60fc94063b5b95d` | Researcher và writer mỗi agent có một generation trong cùng workflow. [Ảnh](../../submission/evidence/cp1-trace-pipeline.png) |
| Feedback | `ce8377a146f97ea16ba8524abd36c664` | Score NUMERIC bằng 1 trên chính trace `adk-request`, comment “The answer was helpful.” [Ảnh](../../submission/evidence/cp1-trace-score.png) |

## CP2 · Baseline và định danh bundle

Digest v1 là `sha256:417e8368e80dc27a`. Đầu vào hash gồm model, params, prompt và tools khi trường đó có mặt. Chuẩn hóa JSON với key sắp xếp ở mọi cấp giúp thay đổi thứ tự YAML vẫn cho cùng digest. Các trường name, description và commit_message mô tả bản phát hành, nên có thể thay đổi nội dung mô tả mà vẫn nhận diện cùng cấu hình chạy.

Trong bản sao tạm, đổi temperature từ 0.2 lên 0.3 sau khi đăng ký làm digest thành `sha256:f749318531a3be89`. CLI dừng trước khi eval vì digest khác registry. Kiểm tra này giữ cho bằng chứng và đích rollback đều chỉ tới đúng nội dung từng chạy. [Log thử nghiệm](../../submission/evidence/cp2-immutable.txt)

Field yếu nhất là `escalate` với 9 lỗi. T004 bị hỏng hàng và T006 chờ hoàn tiền đều có gold `false`. V1 trả `true` cho cả hai. V2 sửa được cả hai, nhưng vẫn bỏ sót chuyển cấp ở T012. Trên v1, T004 có trace `2d2ad21af46b5c729f8c5a4340a7cb48`, T006 có trace `9b833ae26039c76514a800da61120a94`. Trên v2, trace T004 là `e9e4f32a09ea84bf43eb3134784fa62e`, output chuyển từ true sang false. [Lọc v1](../../submission/evidence/cp2-langfuse-filter-v1.png) · [T004 v1](../../submission/evidence/cp2-T004-v1.png) · [T006 v1](../../submission/evidence/cp2-T006-v1.png) · [T004 v2](../../submission/evidence/cp4-T004-v2.png) · [Report v1](../../submission/reports/online-v1.json) · [Report v2](../../submission/reports/online-v2.json)

## CP3 · Quyết định gate

- Với `--limit 10`, candidate có 10 ticket so với mức tối thiểu 15. Gate trả INCONCLUSIVE trước khi đánh giá chất lượng. Cần thu thập thêm mẫu mới có cơ sở phát hành. [Lệnh và kết quả](../../submission/evidence/cp3-gate-inconclusive.txt)
- Với temperature 1.2 trong `scratch/v1-temp.yaml`, gate có đủ 20 ticket để kết luận FAIL. JSON hợp lệ chỉ đạt 85% so với yêu cầu 95%. Score giảm 30 điểm phần trăm so với mức giảm cho phép 2 điểm. Ba check còn lại đạt. [Lệnh và kết quả](../../submission/evidence/cp3-gate-scratch.txt)

So score với production trên cùng ticket giúp phát hiện lỗi ngay cả khi điểm tổng vẫn cao. Điển hình ở CP5, hotfix đạt 91,67% nhưng mất 3,33 điểm phần trăm từ v2.

## CP4 · Candidate v2

Prompt v2 bổ sung điều kiện chuyển cấp, quy tắc P1/P2/P3 và một ví dụ đơn VIP trễ nghiêm trọng. Model vẫn là `logix-mini`. Phép so đo tác động chung của cả thay đổi prompt. [Bundle v2](../../release/bundles/v2.yaml)

| Metric trên 20 ticket | v1 | v2 |
|---|---:|---:|
| Score | 73,33% | 95,00% |
| Category đúng | 95% | 95% |
| Priority đúng | 70% | 100% |
| Escalate đúng | 55% | 90% |
| JSON hợp lệ | 100% | 100% |
| Lỗi trên lượt tra cứu | 0% | 0% |
| P95 mô phỏng | 1.070,8 ms | 1.099,6 ms |
| Chi phí mô phỏng mỗi ticket | 0,000064 USD | 0,000075 USD |

P95 tăng 28,8 ms (2,69%), dưới mức tăng cho phép 30%. Chi phí tăng 0,000011 USD/ticket (17,19%), dưới mức tăng cho phép 100%. [Report baseline](../../submission/reports/rel-106cbae587-baseline.json) · [Gate promote](../../submission/reports/rel-106cbae587-gate.json)

Với judge timeout 0.3, chỉ 15/20 ticket được chấm ở mỗi phía. Coverage 75% thấp hơn yêu cầu 90% nên `rel-209b342b46` tạm dừng. Khi chấm đủ, `rel-106cbae587` promote v2. PR v2 được merge sau check xanh. Workflow được kích hoạt thủ công trực tiếp trên commit của nhánh PR. [Audit](../../release/audit_log.jsonl) · [PR #1](https://github.com/kegacua/K5-Track2-DAY26-LuuDangTuan-2A202603454-LLMOps-AgentOps-Release-Observability/pull/1) · [Ảnh Actions](../../submission/evidence/cp4-pr-green.png)

## CP5 · Sự cố hotfix INC-3454

| Thời điểm UTC ngày 12/12/2026 | Sự kiện | Production sau bước |
|---|---|---|
| 10:56:40 | Promote v2, cơ sở để CLI sinh hotfix | v2 |
| 10:57:31 | Gate chặn v3, `rel-1d26491902` | v2 |
| 10:57:32 | Override diễn tập theo yêu cầu Sales, `rel-d4f70585fb` | v3 |
| Trước rollback | Eval production ghi nhận 6/6 lượt tra cứu lỗi | v3 |
| 10:57:32 | Rollback, `rel-61d41873c2` | v2 |

V3 (`sha256:8a56fb81bb89bbe2`) đổi `order_id` thành `orderId` trong schema `lookup_order`. Backend vẫn đòi `order_id`. Trên T016, tool lỗi, mô hình trả P3 thay vì P2 và mất 2.122,3 ms. Trên T039, tool lỗi, mô hình trả P2 thay vì P1 và mất 2.072,2 ms. Lỗi làm giảm ưu tiên của hai ticket. Trong lần chạy có trace, cả hai span tool đều ghi HTTP 400 và thiếu tham số `order_id`. T016 có trace `9f7232b4eec1ff7fd501820204d7cf41`, T039 có trace `d0a95f3c4c05756eed518882dc7f9f6f`. [Span T016](../../submission/evidence/cp5-trace-hotfix-1.png) · [Span T039](../../submission/evidence/cp5-trace-hotfix-2.png) · [Candidate có trace](../../submission/reports/rel-a94fec9bcd-candidate.json) [Diff v2/v3](../../submission/evidence/cp5-diff.txt) · [Quan sát production sau override](../../submission/reports/eval-hotfix-production.json)

Gate hỏng ba check. Tool error 100% vượt trần 5%. Score giảm 3,33 điểm phần trăm vượt trần 2 điểm. P95 tăng từ 1.099,6 lên 2.119,6 ms, tỉ lệ 1,928 vượt trần 1,3. JSON và chi phí vẫn đạt. **Chỉ dùng hai ngưỡng tuyệt đối hiện có vẫn bắt được sự cố này** nhờ tool error. PR hotfix giữ mở để xem check đỏ. [Gate](../../submission/reports/rel-1d26491902-gate.json) · [PR #2](https://github.com/kegacua/K5-Track2-DAY26-LuuDangTuan-2A202603454-LLMOps-AgentOps-Release-Observability/pull/2) · [Ảnh Actions](../../submission/evidence/cp5-pr-red.png)

Override dùng `emergency-promotion-v1` với ticket `INC-3454` và lý do diễn tập ghi nguyên văn trong audit. Khi vận hành thực tế nên yêu cầu người trực chịu trách nhiệm, thời hạn override và tiêu chí rollback. Với lỗi này, cần test hợp đồng gọi tool bằng `order_id` trên ticket phải tra cứu trước khi xét override. [Audit](../../release/audit_log.jsonl)

Lệnh rollback cần version 2 đã đăng ký, lý do và mã sự cố. Thời gian toàn lệnh trên máy là 0,297 giây. Registry dời nhãn về cấu hình có sẵn, nên không phải build hoặc triển khai lại code. [Lệnh và thời gian đo](../../submission/evidence/cp5-rollback.txt)

### Chạy lại với tracing và mirror registry

Để giữ lịch sử lần chạy đầu, CLI ghi audit của lần tái lập vào thư mục riêng. Langfuse Prompt Management đã đăng ký ba version. Sau rollback, cả registry tái lập và registry lần đầu đều trỏ production về v2. [Registry tái lập](../../submission/evidence/traced-release/registry.json) · [Audit tái lập](../../submission/evidence/traced-release/audit_log.jsonl)

| UTC 12/12 | Release ID | Kết quả |
|---|---|---|
| 11:42:37 | `rel-eabe91b0ed` | Paused, coverage 75% |
| 11:42:43 | `rel-cbd7d7e28a` | Promoted v2, score 95% |
| 11:42:51 | `rel-a94fec9bcd` | Blocked v3, lỗi ở 6/6 lượt tra cứu |
| 11:42:57 | `rel-66e8bd677f` | Override v3 để quan sát production với ticket INC-3454 |
| 11:43:00 | `rel-bac4942e6d` | Rolled back về v2 |

[Gate của lần promote](../../submission/reports/rel-cbd7d7e28a-gate.json) · [Eval production trong lúc override](../../submission/reports/online-override-production.json) · [Eval peak sau rollback của lần đầu, chạy lại với tracing](../../submission/reports/online-v2-peak.json)

## Bonus · Canary và drift

**B1.** Test thứ nhất chọn session có bucket trong khoảng [5, 25). Khi rollout tăng 5% → 25% → 50%, session đang mở vẫn dùng stable. Khi đóng và mở lại cùng ID, router áp dụng tỉ lệ mới. Hash ổn định vẫn có thể rơi sang phía khác của ngưỡng khi ngưỡng thay đổi. Test thứ hai kiểm tra abort trả về đúng các canary còn mở theo thứ tự, cho phép chúng drain và chuyển session mới sang stable. [Hai test canary](../../tests/test_my_canary.py)

**B2.** PSI = 1,2962, mức drift. Tỉ lệ giao trễ tăng từ 15% trong bộ chính cá nhân lên 57,5% trong toàn bộ pool cao điểm. Trên mẫu 20 ticket peak riêng (`ds-9d4f693f4b`), cùng v2 đạt score 83,33%, giảm 11,67 điểm phần trăm. JSON hợp lệ giảm từ 100% xuống 90%. Điều này cho thấy metric phụ thuộc vào tập ticket, dù digest giữ nguyên. Đề xuất theo dõi từ PSI 0,1 và báo động khi PSI > 0,2 lặp lại qua hai cửa sổ đủ mẫu, đồng thời kiểm tra JSON hợp lệ và score theo category trước khi quyết định rollback. [Phân phối và PSI](../../submission/evidence/b2-drift.txt) · [Eval peak](../../submission/reports/eval-v2-peak.json)

## Khó khăn, mức hoàn thành và nguồn

Cả 11 test chạy trên máy đều pass. Các report đầu chạy offline. Các report online dùng cùng mock và ticket, có ID để đối chiếu trực tiếp với Langfuse. CP1 dùng Gemini thật. Ở lần đầu, Example 4 gặp lỗi 429 do giới hạn 5 request/phút. Sau khi bổ sung retry có khoảng chờ, entry point chạy hết và trả đúng trace ID đã nhận score. PR v2 không tự tạo run lúc mở, nên đã dùng workflow_dispatch trên SHA của từng PR. Hai ảnh Actions ghi nhận kết quả thật.

Ước lượng theo các bằng chứng hiện có, chưa bao gồm test ẩn hoặc đánh giá của coach: C1 10/10, C2 15/15, C3 25/25, C4 20/20, C5 20/20, C6 9/10. Tổng tự đánh giá 99/100, bonus dự kiến 10/10. Phần nộp link trên LMS do học viên thực hiện. Bài học từ T039 là một lần đổi tên tham số có thể làm sai mức ưu tiên của ticket P1 ngay cả khi đầu ra vẫn là JSON hợp lệ.

Nguồn gồm đặc tả và dữ liệu trong repo, cùng tài liệu [Google ADK Workflow](https://github.com/google/adk-python/blob/main/docs/guides/workflow/workflow/index.md). OpenAI Codex triển khai code, thiết kế candidate, chạy lab, đối chiếu số liệu, viết báo cáo và thao tác GitHub theo yêu cầu của người dùng.
