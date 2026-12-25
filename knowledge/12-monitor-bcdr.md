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

Thông thường **mỗi region có một host pool riêng** (Q312). Một host pool vẫn chứa được session host ở nhiều region, nhưng với pool Pooled thì không ép được người dùng vào region gần họ. Vì vậy muốn chịu được sự cố mất cả region, phải chuẩn bị **một host pool ở region thứ hai** cùng mọi thứ nó cần. Có ba mô hình:

- **Active-passive**: host pool dự phòng ở region 2 được tạo sẵn (hoặc tạo khi cần) nhưng không phục vụ người dùng. Khi có sự cố, admin chuyển người dùng sang **thủ công**. Rẻ và đủ cho đa số trường hợp. Đáp án khi đề nói "manual failover", "test mỗi 6 tháng", "minimize cost" (Q203, Q274).
- **Active-active**: cả hai region cùng phục vụ người dùng. Không gián đoạn nhưng chi phí cao. Thường dùng hai host pool, khi đó người dùng thấy mục trùng trong client và Learn khuyên tách workspace. Nếu đề yêu cầu active-active mà **chỉ một workspace** thì thêm VM ở region 2 vào **cùng host pool** (Q356).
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
= Trộn hai region trong một pool là active-active, tốn chi phí và không tách được phần dự phòng (Q203, Q274, Q312).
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

## Luyện tập từ đề

Các câu dưới đây được rút gọn từ câu thật trong đề, giữ nguyên tình huống và các lựa chọn chính. Mỗi câu ghi số câu gốc: làm xong, bấm vào số đó để mở câu đầy đủ khi cần xem lại bảng hay hình.

<!-- quiz: de -->
? Có WVDVM-0 (Azure VM), share1 (Azure Files), Image1 (Compute Gallery), Image2 (VHD trong Blob). Dùng Azure Backup (Recovery Services vault) cho được những gì?
@ 194
+ WVDVM-0 và share1
- Cả bốn
- WVDVM-0, share1 và Image2
= Recovery Services vault backup **Azure VM** và **Azure Files**. Image trong gallery không phải đối tượng backup.
? Host pool ở US East cần failover sang US West bằng Azure Site Recovery. Làm gì trước?
@ 198
+ Tạo Recovery Services vault
- Tạo snapshot các session host
- Đổi storage sang GRS
- Tạo host pool mới ở US West
= ASR cần **Recovery Services vault** (ở region đích) trước khi bật replication.
? DR: người dùng chọn một icon, admin failover thủ công, thời gian failover ngắn nhất. Làm gì?
@ 203
+ Tạo thêm host pool ở West US (active-passive)
- Dùng Azure Site Recovery cho session host
- Thêm host ở West US vào chính host pool East US
= Pool dự phòng ở region khác cho failover nhanh nhất. Trộn hai region trong một pool thì không tách được phần dự phòng.
? Azure Advisor báo "No validation environment enabled". Bật lên để kiểm tra được gì?
@ 205
+ Cập nhật dịch vụ AVD trước khi tới các pool production
- Cấu hình bảo mật của session host
- Dung lượng storage của profile
- Khả năng failover sang region khác
= Validation pool nhận bản cập nhật dịch vụ sớm để phát hiện lỗi trước.
? HostPool1 phải vẫn kết nối được nếu một datacenter ở East US hỏng, chi phí thấp nhất. Storage profile nên dùng redundancy nào?
@ 211
- LRS
+ ZRS
- GRS
- GZRS
= Chịu lỗi một zone trong cùng region → **ZRS**; session host trải trên availability zones. GRS/GZRS đắt hơn mức cần.
? Update Management (bản cũ) cho session host. Cần hai điều kiện tiên quyết nào?
@ 216
+ Log Analytics workspace và Azure Automation account
- Application Insights và Network Watcher
- Service Health và Recovery Services vault
= Update Management cũ lưu dữ liệu ở Log Analytics và chạy deployment qua Automation. Nay thay bằng Azure Update Manager.
? Backup FSLogix profile (Azure Files, West US) và data disk (West US). Recovery1, Backup1 ở West US; Recovery2, Backup2 ở East US. Chọn gì?
@ 222
+ Profile → Recovery1, data disk → Backup1
- Profile → Backup1, data disk → Recovery1
- Profile → Recovery2, data disk → Backup2
= Azure Files dùng **Recovery Services vault**, disk dùng **Backup vault**, và vault phải **cùng region**.
? Vault4 là Backup vault. Có backup được VM P3-0 vào Vault4 không?
@ 229
- Có
+ Không
= Azure VM chỉ backup vào **Recovery Services vault**. Backup vault dành cho disk, blob, PostgreSQL…
? Bật AVD Insights cho deployment. Cần gì?
@ 242
+ Log Analytics workspace và Azure Monitor Agent trên session host
- Application Insights và Log Analytics agent (MMA)
- Recovery Services vault và Network Watcher
= Insights dùng Log Analytics + **Azure Monitor Agent** (kèm data collection rule). MMA đã ngừng hỗ trợ.
? Đếm số lần user1 kết nối mỗi ngày trong bảng WVDConnections. Dùng hàm nào?
@ 244
- count()
+ dcount(CorrelationId)
- sum(SessionHostName)
= Mỗi kết nối có nhiều dòng trạng thái cùng `CorrelationId`; `dcount` đếm số kết nối khác nhau.
? Backup share1 (Azure Files chứa FSLogix) bằng Azure Backup. Tạo gì trước?
@ 258
- Backup vault
- Storage account mới
+ Recovery Services vault
= Azure Files backup dùng **Recovery Services vault**.
? DR active-active giữa West Europe và North Europe, người dùng **chỉ thấy một workspace**. Làm gì?
@ 356
+ Tạo VM ở North Europe rồi thêm vào Pool1
- Dùng Site Recovery sao chép session host
- Đặt load balancer liên region trước Pool1
= Dùng chung một host pool thì người dùng chỉ thấy một workspace. Site Recovery là active-passive.
<!-- /quiz -->
