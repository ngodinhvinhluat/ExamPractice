# Image tùy chỉnh và Azure Compute Gallery
<!-- refs: gallery imgver sysprep imagebuilder customimage lang optimize tempdrive -->

Mọi session host trong một host pool phải giống hệt nhau. Cách làm điều đó là tạo **một image chuẩn** (Windows đã cài sẵn ứng dụng, FSLogix, ngôn ngữ, bản cập nhật…) rồi tạo tất cả máy từ image đó. Quy trình gồm bốn bước:

1. **Chuẩn bị** một máy mẫu: cài Windows, ứng dụng, cấu hình.
2. **Generalize** máy mẫu bằng Sysprep, để xóa những gì riêng của máy đó.
3. **Capture** máy mẫu thành image và lưu vào **Azure Compute Gallery**.
4. **Tạo session host** từ image trong gallery.

Bài này đi theo thứ tự ngược lại một chút: trước tiên là cấu trúc của gallery (nơi đích của image), sau đó đến Sysprep, các cách khác để có image (upload từ Hyper-V, Image Builder), và cuối cùng là nên cài gì trong image.

## 1. Azure Compute Gallery chứa image thế nào

![Image phải được generalize trước khi capture, và phải có replica ở region của host pool.](diagrams/image-pipeline.svg)

Gallery tổ chức image thành ba tầng, tạo theo đúng thứ tự từ ngoài vào trong (Q18):

- **Gallery**: kho chứa.
- **Image definition**: mô tả một "dòng" image, ví dụ "Windows 11 multi-session cho phòng kế toán". Definition ghi các thuộc tính chung như OS, Generalized hay Specialized, security type.
- **Image version**: từng bản cụ thể của definition đó (1.0.0, 1.0.1…). Mỗi lần cập nhật image thì tạo version mới.

Các quy tắc hay ra đề:

| Quy tắc | Câu ví dụ |
|---|---|
| Nguồn để tạo image version phải **cùng region** với image definition/version đang tạo | Q33, Q248 |
| Session host AVD phải tạo từ image **Generalized** (đã Sysprep) | Q32, Q47 |
| Image phải có **bản sao (replica)** ở **region của host pool** | Q32, Q59 |
| Muốn thêm region: sửa **replication** của image version, thêm target region. Version mới cũng replicate theo | Q10, Q224 |
| "Latest" là version **số cao nhất** trong các version **không** bật *Exclude from latest* | Q19 |
| VM **Trusted launch** phải dùng definition có security type **Trusted launch** | Q280 |
| Gallery chỉ lưu image. Image trong gallery không sao lưu bằng Azure Backup | Q194 |

**Chọn version khi tạo máy.** Khi tạo VM hay session host từ gallery, bạn có hai cách chọn image. Cách thứ nhất là chọn **đích danh một version**, ví dụ 0.0.1, và máy sẽ dùng đúng version đó dù đã có bản mới hơn. Cách thứ hai là để **latest**, và Azure lấy version số cao nhất không bật *Exclude from latest*. Vì vậy cờ *Exclude from latest* chỉ có tác dụng với cách thứ hai. Nếu đề chỉ cần **một máy** dùng version cũ thì cách ít công nhất là chọn thẳng version đó khi tạo máy, rồi đăng ký máy vào host pool. Không cần bật cờ hay tạo definition mới (Q253).

**Trusted launch cần Gen2.** Trusted launch (Secure Boot, vTPM) chỉ chạy trên VM **Generation 2**. Vì vậy khi tạo session host có security type Trusted launch thì phải chọn image bản **x64 Gen 2**. Máy security type Standard thì chạy được cả Gen 1 (Q246).

<!-- quiz -->
? Thứ tự tạo trong Azure Compute Gallery?
+ Gallery → Image definition → Image version
- Image version → Image definition → Gallery
- Image definition → Gallery → Image version
= Gallery chứa definition, definition chứa các version (Q18).
? Host pool ở West Europe, image version chỉ có replica ở East US. Cần làm gì?
+ Thêm West Europe vào replication của image version
- Đổi region của host pool
- Đổi image sang Specialized
= Image phải có replica ở region của host pool (Q10, Q59).
? "Latest" chọn image version nào?
+ Version cao nhất không bật Exclude from latest
- Version tạo gần nhất
- Version có nhiều replica nhất
= "Latest" là version số cao nhất trong các version không bật *Exclude from latest*, không phụ thuộc ngày tạo (Q19).
<!-- /quiz -->

## 2. Generalize máy mẫu bằng Sysprep

Máy mẫu có những thứ chỉ thuộc về riêng nó: **SID** (mã định danh máy), tên máy, thông tin domain. Nếu nhân bản nguyên trạng, mọi máy tạo ra sẽ trùng các thông tin này. **Sysprep** xóa chúng đi, đưa máy về trạng thái "chưa ai dùng", gọi là **Generalized**.

- Lệnh chuẩn trên Azure: `sysprep /generalize /oobe /shutdown /mode:vm` (Q31, Q280).
- Ngược lại, image **Specialized** giữ nguyên danh tính máy, chỉ hợp để nhân bản đúng một máy cụ thể, không dùng cho session host.
- *Audit mode* là trạng thái **chưa** generalize.
- Trên portal: VM → **Capture** → chọn Generalized → lưu vào gallery (Q251, Q281).
- Cập nhật ứng dụng trong image: tạo máy từ version cũ → cập nhật → Sysprep → capture thành **version mới** (Q157).
- Một image dùng để tạo **nhiều** session host thì bắt buộc phải Sysprep. FSLogix và các registry cấu hình FSLogix thì giữ lại trong image được, còn subnet hay resource group của máy mẫu không ảnh hưởng gì (Q260).

<!-- quiz -->
? Image cho session host AVD phải ở trạng thái nào?
+ Generalized (đã Sysprep)
- Specialized
- Audit mode
= Generalize xóa SID và tên máy, nên mỗi VM tạo ra là duy nhất (Q32, Q47).
<!-- /quiz -->

## 3. Có sẵn đĩa từ Hyper-V: upload lên Azure

Nếu image đã được dựng trên Hyper-V ở văn phòng, có thể upload đĩa đó lên Azure. Azure chỉ nhận định dạng **VHD** (không nhận VHDX) loại **fixed size**, nên phải chuyển đổi trước:

```powershell
Convert-VHD -Path ImageC.vhdx -DestinationPath ImageC.vhd -VHDType Fixed
```

Máy Gen2 vẫn dùng được. Upload lên **Blob storage** (dạng page blob) hoặc thẳng vào managed disk (Q46, Q286, Q311, Q317, Q318).

<!-- quiz -->
? Đĩa Hyper-V `ImageC.vhdx` loại dynamic. Trước khi upload lên Azure cần làm gì?
+ Chuyển sang VHD loại fixed size
- Chuyển sang VHDX loại fixed
- Nén thành file ZIP
= Azure chỉ nhận VHD fixed size (Q46, Q286).
<!-- /quiz -->

## 4. Tự động hóa bằng Azure VM Image Builder

Thay vì tự làm từng bước bằng tay, **Azure VM Image Builder** chạy cả quy trình (tạo máy tạm, cài đặt, Sysprep, capture, lưu vào gallery) từ một mẫu cấu hình:

- Đăng ký resource provider **Microsoft.VirtualMachineImages** (Q266).
- Image Builder chạy dưới một **user-assigned managed identity**, identity này cần quyền trên resource group và gallery (Q257, Q301).
- AVD có sẵn **custom image template** với các bước dựng sẵn như Time zone redirection, Disable Storage Sense, cài language pack, cài FSLogix… Thứ tự làm: tạo Gallery → Definition → **Custom image template** → **Build** (Q302).

<!-- quiz -->
? Azure VM Image Builder cần danh tính nào?
+ User-assigned managed identity có quyền trên resource group/gallery
- System-assigned managed identity của gallery
- Service principal Azure Virtual Desktop
= Image Builder chạy dưới user-assigned managed identity, nên identity này cần quyền ghi vào resource group và gallery (Q257, Q301).
<!-- /quiz -->

## 5. Cài language pack cho image multi-session

Cài thêm ngôn ngữ vào Windows multi-session có một cái bẫy: Windows có tác vụ tự dọn các gói "không dùng", và nó có thể xóa mất gói ngôn ngữ vừa cài. Quy trình đúng:

1. **Tắt scheduled task "Pre-staged app cleanup"** trước khi cài. Nếu không, modern app sẽ mất gói ngôn ngữ (Q29).
2. Cài language pack, Local Experience Pack, rồi cập nhật inbox apps.
3. Ngăn Windows tự gỡ gói không dùng bằng GPO **Turn off cleanup of unused language packs** (tác vụ LPRemove) (Q206).

<!-- quiz -->
? Trước khi cài language pack vào image multi-session nên làm gì?
+ Tắt scheduled task "Pre-staged app cleanup"
- Chạy Sysprep
- Cài AVD Agent
= Nếu không tắt, modern app có thể mất gói ngôn ngữ (Q29).
<!-- /quiz -->

## 6. Nên và không nên cài gì trong image

Nguyên tắc: cài sẵn những thứ **giống nhau trên mọi máy và không phụ thuộc vào máy cụ thể**. Những thứ cần thông tin riêng của từng máy thì để làm sau khi máy được tạo.

- **Nên cài sẵn:** FSLogix, OneDrive (bản per-machine), Teams (bản cho VDI), Microsoft 365 Apps, language pack, bản cập nhật Windows, các tối ưu cho VDI.
- **Image Marketplace có sẵn những gì:** image *Windows 10/11 Enterprise multi-session + Microsoft 365 Apps* trên Marketplace **đã cài sẵn FSLogix**. Dùng image này thì không cần cài FSLogix nữa, chỉ cần cấu hình Profiles (Q44).
- **Không nên:** AVD Agent (cần registration token riêng lúc cài), và script onboarding Defender for Endpoint chạy **trước** Sysprep (sẽ làm mọi máy trùng định danh trong Defender) (Q98, Q116).

Ngoài những thứ cài trong image, môi trường người dùng trên host join domain còn chỉnh được bằng **Group Policy**. Hai cài đặt hay bị hỏi chung: đường dẫn **roaming user profile** đặt được ở **Computer Configuration** (*Set roaming profile path for all users logging onto this computer*) nên một GPO áp cho mọi người trên máy, còn **Folder Redirection** chỉ có ở **User Configuration** (Q249).

<!-- quiz -->
? Script onboarding Defender for Endpoint cho VDI chạy khi nào?
- Trước khi Sysprep image
+ Ở lần khởi động đầu của session host (startup script/GPO)
- Không cần chạy
= Chạy trước Sysprep sẽ làm mọi VM trùng định danh trong Defender (Q98, Q116).
<!-- /quiz -->

## Luyện tập từ đề

Các câu dưới đây được rút gọn từ câu thật trong đề, giữ nguyên tình huống và các lựa chọn chính. Mỗi câu ghi số câu gốc: làm xong, bấm vào số đó để mở câu đầy đủ khi cần xem lại bảng hay hình.

<!-- quiz: de -->
? VM1 đã generalize và tắt. Muốn tạo thêm VM từ image của VM1 trên portal. Việc đầu tiên?
@ 18
+ Tạo Azure Compute Gallery
- Tạo image version
- Tạo image definition
- Tạo snapshot đĩa OS
= Thứ tự phân cấp: gallery → image definition → image version.
? SharedGallery1 ở West Europe, image definition Image1 ở East US. VM nguồn ở West Europe (VM1), East US (VM2), West US (VM3). Tạo image version của Image1 từ VM nào được?
@ 33
- VM1, vì cùng region với gallery
+ VM2
- Cả ba VM
= Nguồn phải **cùng region với image definition/version**. Gallery chỉ là chỗ chứa; replicate sang region khác làm sau.
? Personal host pool ở West US. Image1: West US, Generalized; Image2: West US, Specialized; Image3: West Europe, Generalized. Dùng được image nào?
@ 59
+ Chỉ Image1
- Image1 và Image2
- Image1 và Image3
= Session host cần image **generalized** có replica **cùng region** với host pool.
? GPO Policy1 chỉ có User settings, được link vào OU chứa session host (user ở OU khác). Settings không áp dụng. Cấu hình gì?
@ 127
+ Group Policy loopback processing
- Link Policy1 vào OU CorpUsers bằng WMI filter
- Block inheritance trên WVDHostsOU
= Loopback (Merge/Replace) cho phép user settings của GPO gắn vào OU máy áp dụng cho người đăng nhập máy đó.
? Host dùng custom image và ephemeral OS disk, cần triển khai OneDrive for Business. Hai việc nào?
@ 154
+ Cài FSLogix và cài OneDrive per-machine (/allusers)
- Cài OneDrive per-user và bật Application Masking
- Đóng gói OneDrive bằng MSIX app attach
= Ephemeral disk mất dữ liệu khi reimage, nên profile (cache OneDrive) phải nằm trong FSLogix; OneDrive cài per-machine trong image.
? Pool2 mới ở South India phải dùng Image1 (SIG1, East US), và thay đổi của Image1 phải có ở cả hai region. Làm gì?
@ 224
+ Thêm South India vào target region replication của image version
- Tạo gallery mới ở South India
- Copy VHD sang storage ở South India
= Một gallery replicate image version sang nhiều region; version mới cũng replicate theo.
? Hybrid-joined host cần roaming user profiles và Folder Redirection, ít công nhất. Folder Redirection nằm ở đâu?
@ 249
- Computer Configuration
+ User Configuration
- RDP Properties của host pool
= Folder Redirection chỉ có trong **User Configuration**. Roaming profile path đặt được bằng Computer Configuration cho mọi user trên máy.
? Cần SH2 dùng image version 0.0.1 (cũ hơn bản mới nhất) trong Pool1, ít công nhất. Làm gì?
@ 253
+ Tạo VM SH2 từ version 0.0.1 rồi thêm vào Pool1 bằng registration token
- Đặt Exclude from latest cho 0.0.2 rồi thêm session host
- Tạo image definition mới chỉ chứa 0.0.1
= Khi tạo VM có thể chọn **đúng version** trong gallery; sau đó cài agent với token để vào pool.
? Tạo golden image bằng Azure VM Image Builder trên portal. Dịch vụ và identity nào?
@ 257
+ Image templates với user-assigned managed identity
- Azure Automation với service principal
- Image templates với một user account
= Image Builder (`imageTemplates`) cần **user-assigned managed identity** có quyền trên gallery/resource group.
? Chuẩn bị VM1 để capture vào gallery, ít công nhất. Lệnh sysprep nào?
@ 280
+ sysprep /generalize /oobe /shutdown /mode:vm
- sysprep /audit /reboot
- sysprep /oobe /quit
= `/generalize` xóa thông tin riêng, `/mode:vm` dành cho VM, `/shutdown` để sẵn sàng capture. `/audit` không generalize.
? VM1 là Trusted launch (Gen2). Image definition nào nhận được image version của VM1?
@ 280
- Definition Gen1
- Definition Gen2 security type Standard
+ Definition Gen2 security type TrustedLaunch
= Image version từ VM Trusted launch phải thuộc definition có security type **TrustedLaunch**.
? Dùng custom image template để tạo session host cho Pool1. Tạo gì trước?
@ 301
+ User-assigned managed identity
- Automation account
- FSLogix profile
- Azure Monitor workbook
= Custom image template chạy trên Image Builder, cần managed identity (có custom role) tạo trước.
? Image Hyper-V Gen2 `ImageC.vhdx` (dynamic) đã generalize. Chuẩn bị đĩa thế nào và lưu ở đâu?
@ 317
+ Convert sang VHD fixed-size, lưu trong Azure Blob Storage
- Giữ VHDX dynamic, lưu trong Azure Files
- Convert sang VHDX fixed, lưu trong Azure Files
= Azure chỉ nhận **VHD fixed-size** (page blob hoặc managed disk). Gen2 vẫn được.
<!-- /quiz -->
