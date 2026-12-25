# Lưu trữ profile và FSLogix
<!-- refs: storefs anf anfsvc anfquick anfsmb fsfiles s2d files filestiers filesad filesaadds filesperm filesrbac fileskerb redundancy fslogix fsprofile fscloudcache fsodfc fsexclude fsreg fsperm -->

Trong pool Pooled, người dùng hôm nay vào máy này, mai vào máy khác. Nếu profile Windows (Desktop, Documents, cài đặt ứng dụng, cache Outlook…) nằm trên máy thì mỗi lần đổi máy họ lại thấy một profile trống. **FSLogix** giải quyết việc này: profile của mỗi người được đóng thành **một file đĩa ảo VHD(X)** đặt trên **file share SMB**. Khi người dùng đăng nhập, FSLogix gắn file đó vào máy, nên Windows thấy profile như đang nằm sẵn trên ổ C.

Để FSLogix chạy được cần bốn thứ, và bài này đi lần lượt theo đúng thứ tự dựng hệ thống: **chọn nơi đặt share**, **cho session host xác thực được vào share**, **cấp quyền trên share**, rồi **cấu hình FSLogix trên session host**. Sau đó là các phần mở rộng: loại trừ người dùng, Cloud Cache cho nhiều region, và cách dựng Azure NetApp Files hay Storage Spaces Direct.

## 1. Chọn nơi đặt profile

**Vì sao dùng FSLogix.** Trong pool Pooled, người dùng mỗi lần vào một máy khác, nên profile phải đi theo người. **FSLogix profile container** đáp ứng đủ các yêu cầu đề hay nêu: chạy được trên **Windows Server** lẫn Windows multi-session, lưu profile **trên cloud** (Azure Files, ANF), và giữ cả cache **OneDrive** trong container. Các lựa chọn khác đều thiếu: **User Profile Disks** gắn với RDS cũ và không roaming tốt giữa nhiều máy, **Enterprise State Roaming** chỉ đồng bộ một số thiết lập, còn OneDrive chỉ đồng bộ file chứ không mang cả profile (Q177).

Profile cần **SMB share**. Blob storage không dùng được, trừ Cloud Cache với page blob (ít gặp trong đề). Có bốn lựa chọn, khác nhau chủ yếu ở hiệu năng và công quản trị:

- **Azure Files Standard** (tài khoản StorageV2, ổ HDD): dịch vụ PaaS, rẻ nhất, hiệu năng vừa phải. Hợp với pool nhỏ hoặc khi đề nhấn "minimize cost".
- **Azure Files Premium** (tài khoản FileStorage, ổ SSD): vẫn là PaaS nên ít công quản trị, hiệu năng cao. Đáp án khi đề nói "SSD + minimize administrative effort + cost" (Q48).
- **Azure NetApp Files**: hiệu năng **cao nhất**, độ trễ dưới 1 ms, nhưng đắt (capacity pool tối thiểu 1–4 TiB). Đáp án khi đề nói "highest IOPS / lowest latency" với hàng nghìn người dùng (Q12, Q150).
- **Storage Spaces Direct**: cụm VM tự dựng và tự quản lý. Công quản trị cao, chỉ chọn khi đề bắt buộc tự quản.

**Đăng nhập chậm vì profile.** Nếu share đang nằm trên tài khoản standard thì chuyển sang **Azure Files Premium** và bật **SMB Multichannel** để client mở nhiều kết nối song song. Multichannel chỉ có trên share SSD (Q355).

**Loại storage account (hay bị lừa).** Không phải tài khoản nào cũng có file share:
- **StorageV2 Standard** có Azure Files.
- **FileStorage** có Azure Files Premium.
- **StorageV2 Premium, StorageV1 Premium, BlockBlobStorage, BlobStorage** **không có** file share để chứa FSLogix (Q228, Q296, Q322).
- Đề chỉ yêu cầu chứa được FSLogix và **giảm chi phí** thì chọn StorageV2 **Standard** LRS (Q359).
- Premium file share có dung lượng tối thiểu 100 GiB. Standard có các tier **Transaction optimized / Hot / Cool** (Q21).
- Trong đề có bảng nhiều storage account thì loại hết các tài khoản không có file share trước (Q326), rồi loại tiếp tài khoản **khác region** với host pool. Profile được đọc ghi mỗi lần đăng nhập, nên storage phải **cùng region** với session host để độ trễ thấp (Q276).
- Ngược lại, thứ chỉ cần lưu dạng file VHD như **custom image** thì để trong **blob** của tài khoản **StorageV2 Standard** là rẻ nhất. Profile thì vẫn cần FileStorage hoặc StorageV2 có file share (Q45).

**Dự phòng (redundancy).** Standard hỗ trợ LRS, ZRS, GRS, GZRS. **Premium chỉ có LRS và ZRS**, không có GRS (Q63). Thứ tự mức bảo vệ từ cao đến thấp là GZRS > GRS > ZRS > LRS (đề Q228 xếp GRS > ZRS > LRS). Muốn chịu được **mất cả region** với ít công quản trị thì dùng Azure Files standard với **GRS/GZRS** (Q360). Share ở region phụ chỉ mở được sau khi failover. Muốn chịu được sự cố một datacenter trong cùng region thì dùng **ZRS** và đặt session host trải trên các **availability zone** (Q211).

<!-- quiz -->
? Hàng nghìn người dùng, đề yêu cầu "lowest latency, highest IOPS" cho profile. Chọn gì?
- Azure Files Standard
- Azure Files Premium
+ Azure NetApp Files
= ANF có hiệu năng cao nhất, độ trễ dưới 1 ms (Q12, Q150).
? Loại storage account nào **không** chứa được FSLogix profile?
- StorageV2 Standard
- FileStorage
+ BlockBlobStorage
= BlockBlobStorage chỉ có blob, không có file share (Q228, Q296).
? Premium file share hỗ trợ redundancy nào?
+ LRS và ZRS
- LRS, ZRS và GRS
- Chỉ GRS
= Premium file share không có GRS (Q63).
<!-- /quiz -->

## 2. Cho session host xác thực được vào Azure Files

Khi FSLogix mở file profile, nó truy cập share **bằng danh tính của người dùng**, nên storage account phải hiểu được danh tính đó. Nhờ vậy session host **không cần quyền nào** trên storage account, đây là cách cấp ít quyền nhất cho từng host. Managed identity của VM thì cần role quản trị *Storage File Data SMB MI Admin* (Q344). Cách bật phụ thuộc vào **kiểu join của session host** (xem bài Danh tính):

| Session host join | Bật cho storage account | Người dùng |
|---|---|---|
| **AD DS** | **AD DS authentication**: join storage account vào domain bằng module **AzFilesHybrid** (`Join-AzStorageAccount`) (Q137, Q164, Q334) | Hybrid |
| **Entra Domain Services** | Identity source = **Microsoft Entra Domain Services** (Q114, Q187, Q288) | Người dùng trong Entra ID |
| **Microsoft Entra joined** | **Microsoft Entra Kerberos** (Q160, Q273) | Hybrid. Cloud-only mới có ở dạng preview (Q113). Host phải chạy Windows 10/11 hoặc Windows Server 2022, **không hỗ trợ Server 2019** (Q283). |

<!-- quiz -->
? Host Microsoft Entra joined, profile trên Azure Files. Bật gì cho storage account?
- AD DS authentication (AzFilesHybrid)
+ Microsoft Entra Kerberos
- Microsoft Entra Domain Services
= Host Entra-joined dùng Entra Kerberos (Q160, Q273).
? Host join AD DS on-prem. Join storage account vào domain bằng gì?
+ Module AzFilesHybrid, lệnh `Join-AzStorageAccount`
- Lệnh `Add-Computer`
- Azure Policy
= AzFilesHybrid tạo tài khoản máy cho storage account trong AD (Q137, Q164).
<!-- /quiz -->

## 3. Cấp quyền: luôn cần đủ hai lớp

Xác thực xong, người dùng còn cần **quyền** trên share. Azure Files kiểm tra hai lớp quyền nối tiếp nhau, thiếu một lớp là không mở được profile:

![Thiếu một trong hai lớp là không mở được profile.](diagrams/share-perms.svg)

**Lớp 1: quyền ở mức share (Azure RBAC).** Gán role cho nhóm người dùng trên share:
- **Storage File Data SMB Share Contributor**: đọc và ghi, **đủ cho người dùng FSLogix**.
- *Storage File Data SMB Share Elevated Contributor*: thêm quyền sửa ACL, dành cho admin.
- *Storage File Data SMB Share Reader*: chỉ đọc, không đủ cho profile.

Owner trên storage account **không** cấp quyền dữ liệu SMB, vì đó là quyền quản lý tài nguyên (Q49).

Đề hay cho chọn cặp quyền: share-level là **SMB Share Contributor** (Elevated thì thừa, Reader thì thiếu), và NTFS là **Modify** (chỉ *List folder/read data* thì không đủ để tạo file VHDX). *Storage Blob Data Contributor* là quyền của Blob, không dùng cho Files. Role share-level chỉ gán được cho danh tính **hybrid** (đồng bộ từ AD lên Entra ID), ví dụ nhóm AVDusers của fabrikam.com. Còn quyền NTFS thì gán trên chính thư mục share (Q64, Q78).

**Lớp 2: quyền NTFS trên thư mục và file.** Microsoft khuyến nghị cấu hình sau để mỗi người tự tạo được thư mục profile của mình nhưng không đọc được thư mục của người khác (Q315):

| Ai | Quyền | Áp dụng cho |
|---|---|---|
| Nhóm người dùng AVD | Modify | **This folder only** |
| **CREATOR OWNER** | Modify | **Subfolders and files only** |
| Admin | Full control | This folder, subfolders and files |

Lần đầu sửa NTFS, mount share bằng **storage account key**: `net use F: \\storage1.file.core.windows.net\share1 /user:localhost\storage1 <key>` (Q284).

<!-- quiz -->
? Quyền NTFS cho nhóm người dùng AVD trên share FSLogix nên là gì?
+ Modify, áp dụng This folder only
- Full control, áp dụng This folder, subfolders and files
- Read, áp dụng Subfolders and files only
= Nhóm người dùng chỉ cần tạo thư mục của mình ở gốc share (Q315).
? CREATOR OWNER nên có quyền gì?
+ Modify, áp dụng Subfolders and files only
- Full control, áp dụng This folder only
- Không cần quyền
= Người tạo thư mục profile có quyền trên chính thư mục đó, nhưng không thấy thư mục của người khác (Q315).
<!-- /quiz -->

## 4. Cấu hình FSLogix trên session host

Cuối cùng, FSLogix trên mỗi session host cần biết **có bật không** và **profile nằm ở đâu**. Nếu session host dùng image Marketplace *multi-session + Microsoft 365 Apps* thì FSLogix đã cài sẵn, nên khi share và quyền đã xong, bước còn lại chỉ là đặt hai giá trị dưới đây (Q44). Cấu hình nằm trong registry `HKLM\SOFTWARE\FSLogix\Profiles` (thường đặt bằng GPO hoặc Intune):

| Giá trị | Tác dụng |
|---|---|
| `Enabled` = 1 | Bật Profile Container |
| `VHDLocations` | Đường dẫn **UNC** tới share: `\\storage1.file.core.windows.net\profiles` (Q27, Q153). **Không** dùng `https://` hay `blob.core` |
| `CCDLocations` | Thay cho VHDLocations khi dùng **Cloud Cache** (mục 6): `type=smb,connectionString=\\…;type=smb,connectionString=\\…`. **Không để cùng VHDLocations** (Q144, Q161) |
| `PreventLoginWithFailure` = 1 | Không gắn được profile thì chặn đăng nhập, thay vì tạo profile cục bộ tạm (Q178) |
| `RedirXMLSourceFolder` | Thư mục chứa **redirections.xml**, file liệt kê các thư mục bị loại khỏi profile (Q156, Q176) |
| `ObjectSpecific\<SID>` | Cấu hình riêng cho từng user/group, tên khóa phải là **SID** (Q88, Q90) |

Office Container (ODFC), loại container riêng cho dữ liệu Office, có nhánh `HKLM\SOFTWARE\Policies\FSLogix\ODFC`. Nếu dùng GPO thì copy template: `fslogix.admx` vào `C:\Windows\PolicyDefinitions`, `.adml` vào `PolicyDefinitions\en-US` (Q188).

**Thử tay:** chọn kiểu join và nơi lưu, xem các bước cần làm, rồi sửa registry để lab báo lỗi. Các nút "Tìm lỗi" nạp sẵn cấu hình sai hay gặp trong đề.

<!-- widget: fslogix -->

<!-- quiz -->
? Giá trị `VHDLocations` nào đúng?
+ `\\storage1.file.core.windows.net\profiles`
- `https://storage1.file.core.windows.net/profiles`
- `\\storage1.blob.core.windows.net\profiles`
= FSLogix cần đường dẫn UNC tới SMB share (Q27, Q153).
? Dùng Cloud Cache thì đặt đường dẫn ở đâu?
+ Chỉ trong `CCDLocations`
- Cả `VHDLocations` và `CCDLocations`
- Chỉ trong `VHDLocations`
= Không để CCDLocations cùng VHDLocations (Q144, Q161).
? Không gắn được profile thì phải chặn đăng nhập. Đặt giá trị nào?
+ `PreventLoginWithFailure = 1`
- `DeleteLocalProfileWhenVHDShouldApply = 1`
- `Enabled = 0`
= PreventLoginWithFailure chặn đăng nhập thay vì tạo profile cục bộ (Q178).
<!-- /quiz -->

## 5. Loại trừ người dùng bằng nhóm Include/Exclude

Mặc định FSLogix áp cho mọi người. Để chọn ai dùng, ai không, mỗi session host có các **nhóm local**: *FSLogix Profile Include List* (mặc định chứa Everyone), *Profile Exclude List*, và tương tự *ODFC Include/Exclude List* cho Office Container.

- Một người nằm trong cả hai nhóm thì **Exclude thắng Include** (Q109, Q158).
- Muốn một admin chỉ dùng profile cục bộ: thêm họ vào **Profile Exclude List** (Q340).
- Muốn một nhóm người dùng không dùng profile container thì cũng thêm nhóm đó vào **Profile Exclude List** (đặt hàng loạt bằng GPO Restricted Groups hoặc Intune). Application Masking, AppLocker hay RDP Properties không điều khiển việc này (Q145).
- Vì là nhóm local, mỗi máy xét theo nhóm **của chính máy đó**.

<!-- quiz -->
? User1 thuộc cả Profile Include List và Profile Exclude List. Kết quả là gì?
- Dùng FSLogix profile
+ Không dùng FSLogix, dùng profile cục bộ
- Không đăng nhập được
= Exclude thắng Include (Q109, Q158).
<!-- /quiz -->

## 6. Cloud Cache: giữ profile khi mất một region

Với VHDLocations, profile chỉ nằm ở một nơi. Nếu storage ở region đó gặp sự cố thì người dùng mất profile. **Cloud Cache** khắc phục điều này: FSLogix ghi profile **đồng thời** lên nhiều vị trí (ví dụ storage ở 2 region) và đọc từ một **cache cục bộ** trên máy.

![Profile Container dùng một vị trí. Cloud Cache ghi đồng thời lên nhiều vị trí và đọc từ cache cục bộ.](diagrams/fslogix-paths.svg)

- Cloud Cache là đáp án cho yêu cầu "replicate **đồng bộ** giữa 2 region" hoặc "giữ profile khi mất một region" (Q227, Q341).
- So sánh với **GRS**: GRS cũng sao chép sang region khác nhưng **không đồng bộ** và cần failover thủ công, nên không đáp ứng yêu cầu đồng bộ.
- Khi cấu hình loại trừ antivirus, nhớ thêm **cả hai** vị trí của Cloud Cache (Q83).

<!-- quiz -->
? Cần profile replicate đồng bộ giữa hai region. Chọn gì?
+ FSLogix Cloud Cache với storage ở hai region
- Storage account GRS
- Azure Backup
= GRS replicate không đồng bộ. Cloud Cache ghi đồng thời lên nhiều vị trí (Q227, Q341).
<!-- /quiz -->

## 7. Dựng Azure NetApp Files

Nếu chọn Azure NetApp Files ở mục 1, quy trình dựng đi từ ngoài vào trong:

1. Đăng ký resource provider **Microsoft.NetApp**.
2. Tạo **NetApp account**.
3. Tạo **capacity pool**, chọn service level Standard, Premium hoặc Ultra.
4. Tạo **Active Directory connection** để volume join domain. Bước 3 và 4 có thể đổi chỗ.
5. Tạo **SMB volume**, trên một subnet đã delegate cho Microsoft.NetApp/volumes.

Đề hay hỏi thứ tự này dưới nhiều dạng: bắt đầu từ resource provider (Q39), từ sau khi đã đăng ký provider (Q22, Q34), hoặc từ sau khi đã có NetApp account (Q162). Chỉ cần nhớ chuỗi trên rồi cắt đúng đoạn đề hỏi. Không cần tạo storage account hay Azure file share.

**ANF bắt buộc có domain.** SMB volume của ANF phải join **AD DS** hoặc **Entra Domain Services**. Nếu người dùng là **cloud-only** và session host chỉ **Microsoft Entra joined** thì không dùng được ANF. Khi đó chọn **Azure Files** với **Microsoft Entra Kerberos**, và đường dẫn profile vẫn đặt ở `HKLM\Software\FSLogix\Profiles\VHDLocations` (Q170).

Sao lưu bằng **snapshot policy**. Người dùng tự khôi phục file qua tab Previous Versions (Q195, Q212).

<!-- quiz -->
? Bước đầu tiên khi triển khai Azure NetApp Files?
+ Đăng ký resource provider Microsoft.NetApp
- Tạo SMB volume
- Tạo capacity pool
= Thứ tự: provider → NetApp account → capacity pool → AD connection → SMB volume.
<!-- /quiz -->

## 8. Storage Spaces Direct

Nếu phải tự dựng file server cụm trên VM:

- Cần feature **Failover Clustering**. Witness dùng **Cloud Witness** (một storage account) (Q15).
- Không có witness thì cần tối thiểu **3 node** (Q56).
- Kiểu mirror 3 chiều chịu được **2 lỗi cùng lúc** (Q272).

<!-- quiz -->
? Storage Spaces Direct không có witness cần tối thiểu bao nhiêu node?
- 2
+ 3
- 4
= Không có witness thì cần ít nhất 3 node (Q56).
<!-- /quiz -->

## Luyện tập từ đề

Các câu dưới đây được rút gọn từ câu thật trong đề, giữ nguyên tình huống và các lựa chọn chính. Mỗi câu ghi số câu gốc: làm xong, bấm vào số đó để mở câu đầy đủ khi cần xem lại bảng hay hình.

<!-- quiz: de -->
? Share1 cần SSD, ít nhất 100 GB; Share2 cần chuyển giữa tier Transaction optimized và Cool trên HDD. "Minimize costs". Chọn loại storage account?
@ 21
+ Share1: FileStorage (premium), Share2: Standard general-purpose v2
- Share1: BlockBlobStorage, Share2: General-purpose v1
- Cả hai: Standard general-purpose v2
= SSD cho Azure Files = **premium FileStorage** (tối thiểu 100 GiB). Tier Transaction optimized/Hot/Cool chỉ có ở file share **GPv2 standard**.
? Tạo volume Azure NetApp Files cho profile. Bước đầu tiên?
@ 39
+ Đăng ký resource provider Microsoft.NetApp
- Tạo capacity pool
- Tạo volume SMB
- Tạo NetApp account
= Thứ tự: đăng ký provider → NetApp account → capacity pool → volume.
? User2 có role Owner trên storage2 và muốn mount share4 bằng tài khoản Windows (Kerberos AD). Được không?
@ 49
- Được, Owner có mọi quyền
+ Không, cần role Storage File Data SMB Share Contributor (hoặc Reader)
- Được nếu share bật identity-based access
= Owner là role **control plane**. Dữ liệu SMB cần role data-plane *Storage File Data SMB Share …*.
? Session host truy cập FSLogix trên Profiles1 (storage join fabrikam.com). Nhóm AVDusers cần hai lớp quyền nào?
@ 78
+ Azure RBAC SMB Share Contributor (share-level) và NTFS permissions (thư mục)
- Chỉ Owner trên storage account
- Storage Account Contributor và Remote Desktop Users
= Azure Files cần **hai lớp**: role share-level và quyền NTFS. Owner là control plane.
? User1 thuộc Group1 (Include list) và Group3 nằm trong Group2 (Exclude list). Desktop không được lưu. Sửa sao cho ít ảnh hưởng người khác nhất?
@ 109
- Thêm User1 trực tiếp vào Include list
- Xóa Group2 khỏi Exclude list
+ Gỡ User1 khỏi Group3
- Gỡ Group3 khỏi Group2
= Với FSLogix, **Exclude thắng Include**. Gỡ Group3 khỏi Group2 sẽ ảnh hưởng cả User2.
? Chuyển session host sang FSLogix Cloud Cache. Làm gì với registry?
@ 144
+ Xóa VHDLocations và thêm CCDLocations
- Thêm CCDLocations, giữ VHDLocations
- Đặt VHDLocations trỏ tới hai share
= `CCDLocations` và `VHDLocations` không được cùng tồn tại; có cả hai thì FSLogix dùng VHDLocations.
? Cần file cấu hình để loại trừ một số thư mục khỏi profile container khi sign out. Đặt tên file là gì?
@ 176
- exclusions.xml
+ redirections.xml
- profile.json
- fslogix.ini
= Thư mục loại trừ khai báo trong **redirections.xml**, đặt ở `RedirXMLSourceFolder`.
? Profile nằm trên Azure NetApp Files Volume1. Muốn người dùng tự khôi phục file. Làm gì?
@ 212
- Tạo Recovery Services vault
- Tạo Backup vault
+ Tạo snapshot policy cho Volume1
- Tạo volume mới
= Snapshot hiện trong Previous Versions của share SMB. Azure Backup là khôi phục do admin làm.
? Host Microsoft Entra joined (tenant hybrid), share1 trên Azure Files sẽ chứa FSLogix. Bật gì cho share1?
@ 273
- Microsoft Entra Domain Services authentication
+ Microsoft Entra Kerberos
- Security profile Maximum security
= Host Entra joined lấy Kerberos ticket từ **Entra Kerberos**. Entra DS dành cho host join managed domain.
? Host join Microsoft Entra Domain Services, profile trên share1. Bước đầu tiên?
@ 288
+ Bật identity source Microsoft Entra Domain Services cho storage1
- Đặt VHDLocations trên session host
- Gán Storage File Data SMB Share Reader
= Thứ tự: identity source → role SMB Share Contributor + NTFS → registry FSLogix. Reader không đủ cho profile.
? storage1: StorageV2 Standard; storage2: StorageV2 Premium; storage3: BlobStorage; storage4: StorageV1 Premium. Tài khoản nào chứa được FSLogix?
@ 322
+ storage1
- storage2
- storage3
- storage4
= Premium StorageV2/V1 chỉ có page blob; BlobStorage không có file share. Chỉ storage1 có Azure Files.
? Cloud Cache với hai storage account. Giá trị `Enabled` và tên khóa chứa hai đường dẫn là gì?
@ 161
+ Enabled = 1, CCDLocations
- Enabled = 0, VHDLocations
- Enabled = 1, VHDLocations
= Bật Profile Container bằng `Enabled = 1`; Cloud Cache liệt kê các vị trí trong `CCDLocations`, cách nhau bằng `;`.
? Profile đặt trên Azure Files **standard**, người dùng đăng nhập chậm. Cách nào tốn ít công quản trị nhất?
@ 355
+ Tạo lại share trên Azure Files Premium và bật SMB Multichannel
- Dựng Storage Spaces Direct
- Dùng Azure File Sync với cloud tiering
= Share SSD có độ trễ thấp. SMB Multichannel mở nhiều kết nối song song và chỉ có trên share SSD.
<!-- /quiz -->
