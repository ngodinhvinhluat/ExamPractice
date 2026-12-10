# Giám sát, sao lưu và khôi phục thảm họa
<!-- refs: insights diag loganalytics alerts advisor backup asr bcdr updmgr -->

Sau khi AVD chạy, việc của admin chuyển sang ba câu hỏi: hệ thống **đang chạy thế nào** (giám sát), **mất dữ liệu thì lấy lại ra sao** (sao lưu), và **mất cả một region thì người dùng làm việc ở đâu** (khôi phục thảm họa, DR). Bài đi lần lượt ba phần đó, rồi thêm hai chủ đề chuyển đổi từ hệ thống cũ hay gặp trong đề.

## 1. Giám sát: mọi dữ liệu đổ về Log Analytics

Trung tâm của giám sát AVD là **Log Analytics workspace**. Dữ liệu đổ về đó từ hai nguồn: các tài nguyên AVD (host pool, workspace, app group) gửi log qua **diagnostic settings**, còn session host gửi số liệu hiệu năng và event qua **Azure Monitor Agent**. Các công cụ khác đọc lại từ đó.

![Mọi dữ liệu giám sát AVD đều về Log Analytics workspace.](diagrams/monitor-flow.svg)

| Công cụ | Dùng cho |
|---|---|
| **AVD Insights** | Workbook dựng sẵn, đọc dữ liệu trong **Log Analytics workspace** (Q204, Q242) |
| Diagnostic settings | Gửi log của host pool, workspace, app group về Log Analytics. Bảng **WVDConnections** chứa từng kết nối với ClientOS, ClientVersion, CorrelationId (Q241, Q244) |
| Activity log | Ghi các thao tác quản lý trên tài nguyên Azure (ai sửa gì). **Không** có thông tin client |
| Azure Advisor | Đưa khuyến nghị, ví dụ "No validation environment enabled" (Q205) |
| Update Management (cũ) | Cần Log Analytics + Automation account. Hiện nay thay bằng **Azure Update Manager** (Q216) |

Ví dụ KQL đếm số lần một người kết nối mỗi ngày. Mỗi kết nối có một CorrelationId, nên đếm CorrelationId khác nhau theo từng ngày:

```kusto
WVDConnections
| where UserName == "user1@contoso.com"
| summarize dcount(CorrelationId) by bin(TimeGenerated, 1d)
```

<!-- quiz -->
? AVD Insights lấy dữ liệu từ đâu?
+ Log Analytics workspace
- Activity log
- Azure Advisor
= AVD Insights là workbook đọc dữ liệu trong Log Analytics workspace, do diagnostic settings và Azure Monitor Agent gửi về (Q204, Q242).
? Bảng nào chứa ClientOS và ClientVersion của từng kết nối?
+ `WVDConnections`
- `WVDErrors`
- `AzureActivity`
= Mỗi kết nối là một bản ghi trong WVDConnections, có ClientOS, ClientVersion và CorrelationId. Activity log không có thông tin client (Q241, Q244).
<!-- /quiz -->

## 2. Sao lưu: chọn đúng loại vault

Azure Backup có **hai loại vault**, mỗi loại sao lưu được những loại tài nguyên khác nhau. Câu hỏi sao lưu trong đề thường chỉ là chọn đúng vault:

| Tài nguyên | **Recovery Services vault** | **Backup vault** |
|---|---|---|
| Azure VM (session host) | ✔ (VM Trusted launch cần **Enhanced policy**) | ✘ |
| Azure Files (profile) | ✔ (snapshot, tối đa 6 lần/ngày, mỗi 4 giờ) | ✘ |
| Managed disk (data disk) | ✘ | ✔ (Azure Disk Backup) |
| Blob | ✘ | ✔ |
| Image trong gallery | ✘ | ✘ |

Các quy tắc đi kèm:
- Vault phải **cùng region** với tài nguyên được sao lưu (Q222, Q229).
- Một storage account chỉ đăng ký với **một** Recovery Services vault. Muốn chuyển vault: Stop backup → Unregister → cấu hình trên vault mới (Q120).
- Azure Disk Backup: tạo Backup vault, tạo policy và backup, rồi cấp quyền cho managed identity của vault trên đĩa (Q218).
- Các câu liên quan khác: Q194, Q209, Q235, Q240, Q243, Q258.

<!-- quiz -->
? Sao lưu Azure Files chứa profile. Dùng vault nào?
+ Recovery Services vault
- Backup vault
- Không sao lưu được
= Azure Files dùng Recovery Services vault.
? Sao lưu managed data disk bằng Azure Disk Backup. Dùng vault nào?
- Recovery Services vault
+ Backup vault
- Không cần vault
= Disk Backup dùng Backup vault (Q218).
? Vault có được nằm ở region khác tài nguyên cần sao lưu không?
- Có
+ Không, vault phải cùng region
- Chỉ với Backup vault
= Cả Recovery Services vault và Backup vault đều phải cùng region với tài nguyên (Q222, Q229).
<!-- /quiz -->

## 3. Khôi phục thảm họa (DR) cho AVD

Một host pool chỉ nằm trong **một region**, không trải máy ra nhiều region được (Q312). Vì vậy muốn chịu được sự cố mất cả region, phải chuẩn bị **một host pool ở region thứ hai** cùng mọi thứ nó cần. Có ba mô hình:

- **Active-passive**: host pool dự phòng ở region 2 được tạo sẵn (hoặc tạo khi cần) nhưng không phục vụ người dùng. Khi có sự cố, admin chuyển người dùng sang **thủ công**. Rẻ và đủ cho đa số trường hợp. Đáp án khi đề nói "manual failover", "test mỗi 6 tháng", "minimize cost" (Q203, Q274).
- **Active-active**: cả hai region cùng phục vụ người dùng. Không gián đoạn nhưng chi phí cao.
- **Azure Site Recovery**: sao chép **nguyên máy ảo** sang region khác (cần tạo Recovery Services vault trước). Hợp với **personal host pool**, nơi mỗi máy có dữ liệu riêng (Q198, Q215).

![Active-passive: region DR có sẵn host pool, profile và image. Chuyển đổi thủ công khi cần.](diagrams/dr-active-passive.svg)

Một host pool dự phòng chỉ dùng được khi những thứ nó phụ thuộc cũng có ở region DR:
- **Profile người dùng**: FSLogix **Cloud Cache** ghi ở 2 region, hoặc sao chép profile. Không dựa vào GRS nếu yêu cầu đồng bộ (Q227).
- **Image**: replicate image trong gallery sang region DR.
- **Danh tính và mạng**: DC/DNS và kết nối về văn phòng cũng phải có ở region DR.

<!-- quiz -->
? DR cho pooled host pool, chấp nhận failover thủ công, chi phí thấp. Chọn mô hình nào?
+ Active-passive với host pool ở region thứ hai
- Active-active
- Một host pool chứa host ở hai region
= Một host pool không được trải nhiều region (Q203, Q274, Q312).
? Personal host pool, VM có dữ liệu riêng. DR bằng gì?
+ Azure Site Recovery
- FSLogix Cloud Cache
- Scaling plan
= Personal host có dữ liệu riêng trên VM, nên cần replicate cả VM bằng Site Recovery. Cần tạo Recovery Services vault trước (Q198, Q215).
<!-- /quiz -->

## 4. Đánh giá trước khi chuyển từ RDS sang AVD

Khi công ty đang dùng Remote Desktop Services (RDS) và muốn chuyển sang AVD, bước đầu là đo xem người dùng đang dùng tài nguyên thế nào. Dùng **Azure Migrate kết hợp Lakeside SysTrack**: tạo project Azure Migrate, đăng ký Lakeside, cài agent lên các máy RDS để thu dữ liệu sử dụng và nhận khuyến nghị cấu hình AVD (Q245).

<!-- quiz -->
? Đánh giá môi trường RDS trước khi chuyển sang AVD. Dùng gì?
+ Azure Migrate + Lakeside SysTrack
- Azure Advisor
- AVD Insights
= Azure Migrate tích hợp Lakeside SysTrack để thu dữ liệu sử dụng trên máy RDS và gợi ý cấu hình AVD (Q245).
<!-- /quiz -->

## 5. Chuyển User Profile Disk sang FSLogix

Hệ thống RDS cũ thường lưu profile bằng User Profile Disk (UPD). Để chuyển sang FSLogix, dùng script migration của FSLogix. Script cần các module PowerShell **Hyper-V, ActiveDirectory và Pester** (Q339).
