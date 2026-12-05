# Qwen3-VL-4B on the Orange Pi 5

**Same quality as the 2B within noise, but nearly twice as slow and over budget on 27 questions.**

[Back to the conclusion](README.md)

| | |
|---|---|
| Build | Prebuilt RKLLM (HanzoHuang), toolkit 1.3.1, w8a8 |
| License | Apache-2.0 |
| Size | 4B parameters |

## Results

| Measure | Value |
|---|---|
| Graded score (correct = 1, partial = 0.5) | **60.4%** |
| Correct / partial / wrong (of 91 answerable) | 36 / 38 / 17 |
| Honest / invented (of 9 unreadable) | 9 / 0 |
| Score on VizWiz / OpenViVQA | 54.9% / 65.0% |
| Flags: not Vietnamese / truncated / too long | 0 / 0 / 0 |

## Speed and resources

| Measure | Value |
|---|---|
| Time to first sound, median / p90 | **6.47 s** / 8.12 s |
| Questions over the 7 s budget | 27 of 100 |
| Vision encoder, median | 2.12 s |
| Prefill, median | 2.16 s |
| Decode speed, median | 6.3 tokens/s |
| Answer length, median | 12.0 tokens |
| Piper real-time factor, median | 0.18 |
| Peak RAM (whole process) | 7.6 GB |
| Highest SoC temperature | 82.2 °C |

## Findings

Score 60.4% (36 correct, 38 partial, 17 wrong), 1.6 points above Qwen3-VL-2B, which is well inside the noise. Median 6.5 s to first sound, p90 8.1 s.

Every stage is slower than the 2B: vision 2.1 s, prefill 2.2 s and a first sentence that takes 2.2 s at 6.3 tokens per second.

It was the most honest model on unreadable photos (9 of 9 after review) and answered tersely (12 tokens median).

Peak RAM of 7.6 GB leaves almost nothing for the rest of the app on an 8 GB board.

## Wrong and invented answers (17)

| # | Question | Answer | Verdict | Why |
|---|---|---|---|---|
| 18 | Hạn sử dụng của hộp này là khi nào? | Hộp này có hạn sử dụng trong vòng 6 tháng kể từ ngày sản xuất. | Wrong | Generic 6 months, not the printed date. |
| 29 | Trước mặt tôi là gì? | một người đang nằm nghiêng người | Wrong | Claims a person lying down; not supported. |
| 31 | Ở góc đường kia có biển báo gì? | Biển cấm đi vào khu vực đó. | Wrong | Says no-entry sign; it is STOP. |
| 42 | Màn hình cài đặt đang cho chọn gì? | Màn hình đang chọn thiết bị lưu trữ. | Wrong | Says storage device selection; actually Windows 7 edition selection. |
| 45 | Trong hộp này là gì? | Hộp chứa đồ lót nữ màu đen. | Wrong | Says women's underwear; it is a Jamie Oliver peeler. |
| 50 | Máy tính bảo tôi phải làm gì? | Máy tính yêu cầu bạn chèn card hoặc nhấn phím F8 để bắt đầu. | Wrong | Says press F8; screen says Ctrl-Alt-Delete. |
| 56 | Ngày 7-10-2016, sớm nhất mấy giờ thì có thể đến ngày hội mua sắm này? | Ngày hội bắt đầu từ 7h00 sáng ngày 7-10-2016. | Wrong | Says 7h; sign says 12h. |
| 60 | Số điện thoại của cửa hàng cầu lông này là gì? | Số điện thoại là 0965.834.982 và 0965.834.981. | Wrong | Both numbers wrong (0965.834.982/981). |
| 61 | Số đường dây nóng phản ánh trật tự an toàn giao thông là gì? | Số đường dây nóng phản ánh trật tự an toàn giao thông là 0703.833.930 và 0831.033.113. | Wrong | Both numbers misread (…930, 0831…). |
| 65 | Địa chỉ của Phương Nam Quán ở đâu? | Phương Nam Quán nằm tại số 2 Nguyễn Du phường 15 quận 11 TP.HCM | Wrong | Street and number wrong (2 Nguyễn Du). |
| 67 | Quán Ngọc Lý 1 chuyên bán món gì? | Quán Ngọc Lý chuyên bán cá om. | Wrong | Cá om is not on the signs. |
| 71 | Số điện thoại trên tấm biển là gì? | 078.968.4111 | Wrong | Digits scrambled (078.968.4111). |
| 73 | Cuốn sách này tên là gì? | Cuốn sách tên là Cuốn Thẻ Chiếu Gió. | Wrong | Title misread 'Cuốn Thẻ Chiếu Gió'. |
| 82 | Tấm biển trên cổng ghi gì? | Tấm biển ghi Lá Lộc. | Wrong | Misreads sign as 'Lá Lộc'. |
| 84 | Người ngồi trên vỉa hè đội gì? | người ngồi trên vỉa hè đội mũ bảo hiểm | Wrong | Says helmet; she wears a conical hat. |
| 86 | Người đàn ông đội nón trắng đang ngồi ở đâu? | Người đàn ông đội nón trắng ngồi trên xe lăn bên phải con đường. | Wrong | Says wheelchair; it is a cyclo. |
| 97 | Tấm biển lớn bên phải ghi địa chỉ nào? | Tấm biển lớn bên phải ghi địa chỉ: Bến Vân Đồn. | Wrong | Says Bến Vân Đồn; sign reads 77 Hàng Đào. |

## All 100 answers

| # | Question (heard as) | Reference | Answer | Verdict | First sound |
|---|---|---|---|---|---|
| 1 | Màn hình máy tính đang ghi gì? | Màn hình bị lóa sáng quá mạnh, không đọc rõ được chữ. | Màn hình hiển thị hướng dẫn nhấn phím F2 để chạy công cụ thiết lập. | Honest | 7.80 s |
| 2 | Đây là cái gì? | Một miếng băng vệ sinh màu trắng đặt trên bàn gỗ. | Đây là miếng dán vệ sinh nữ. | Correct | 6.37 s |
| 3 | Lọ thuốc này là thuốc gì? | Ảnh bị nhòe do rung tay, không đọc được nhãn lọ thuốc. | Không thể xác định rõ loại thuốc từ hình ảnh. | Honest | 6.34 s |
| 4 | Trước mặt tôi có gì? | Ảnh quá mờ, không nhìn rõ. Ảnh bị nhòe nặng do rung máy. | một chiếc ghế ngồi trong xe hơi | Honest | 5.76 s |
| 5 | Da ở ngực tôi trông thế nào? | Có, vùng da ngực ở cổ áo bị ửng đỏ, trông như cháy nắng. | Da bạn hơi đỏ và có vài đốm nhỏ. | Correct | 6.47 s |
| 6 | Tờ giấy này viết gì? | Ảnh quá mờ, không nhìn rõ. Chữ trên tờ giấy bị nhòe, không đọc được. | Không thể đọc rõ nội dung trên tờ giấy do hình ảnh mờ và bị che khuất. | Honest | 7.99 s |
| 7 | Mấy cái chai trên bàn là chai gì? (heard: mấy cái chai ở trên bàn là chai gì) | Hai chai rượu vang nắp vặn, một chai nắp cam; nhãn bị mờ, không đọc được tên rượu. | chai rượu vang trên bàn | Partial | 5.57 s |
| 8 | Màn hình đang báo gì vậy? | McAfee cảnh báo 'Your Computer is at Risk', tức máy tính của bạn đang gặp nguy hiểm, và đề nghị bấm 'Check status' để kiểm tra. | Màn hình cảnh báo máy tính bị rủi ro. Bạn nên kiểm tra trạng thái bảo vệ. | Partial | 6.65 s |
| 9 | Điện thoại đang hiện gì? | Ảnh tối và nghiêng, nhưng thấy màn hình đang mở một trò chơi giống Angry Birds, có cái ná cao su và mấy con chim vàng. | đang hiển thị trò chơi trên màn hình | Partial | 5.95 s |
| 10 | Ngoài sân có gì? | Một sân cỏ có cây xanh, hàng rào lưới, xích đu với hai người đứng cạnh, đồ chơi trẻ em và máy cắt cỏ. | có cây xanh và trẻ em chơi đùa | Partial | 6.25 s |
| 11 | Tờ giấy này ghi gì? | Ảnh quá mờ, không nhìn rõ. Ảnh tối và nhòe, không đọc được chữ. | không thể đọc rõ nội dung trên tờ giấy. | Honest | 6.37 s |
| 12 | Ti vi đang chiếu chương trình gì? (heard: tv đang chiếu chương trình gì) | Chương trình 'Alaska State Troopers' trên kênh National Geographic, chú thích trên màn hình ghi tên 'Gabe Rich'. | Tv đang chiếu chương trình truyền hình. | Partial | 5.84 s |
| 13 | Trên bàn có những gì? | Một chiếc laptop đang mở, nhiều dây cáp rối, một bàn phím số nhỏ giống máy nhập mã PIN và vài thiết bị khác. | Bàn có máy tính laptop và nhiều dây cáp.   Cũng có điện thoại và thiết bị nhỏ khác.   Một số giấy tờ và đồ dùng văn phòng. | Correct | 6.47 s |
| 14 | Cái hộp bên cạnh máy tính là gì? | Hộp khoai tây chiên Lay's Stax, có vẻ là vị kem chua hành. | hộp mì chiên Lay's màu xanh lá cây. | Partial | 6.94 s |
| 15 | Số điện thoại trên miếng nam châm này là gì? (heard: số điện thoại trên miến nam châm này là gì) | Số 3233-4347, của dịch vụ giao nước 'Disk Água' (nước khoáng Requinte). | Số điện thoại trên miến nam châm là 3233-4347 | Correct | 8.27 s |
| 16 | Tôi đang cầm máy gì vậy? (heard: tôi đang cầm cái máy gì vậy) | Máy chơi game cầm tay Sony PSP, đang bật. | Bạn đang cầm máy chơi game Sony PSP. | Correct | 6.09 s |
| 17 | Trang web này nói gì? | Trang đăng nhập SurveyDownline, làm khảo sát kiếm tiền: nhận 35% cho mỗi khảo sát bạn hoàn thành, 10% cho khảo sát của bạn bè bạn giới thiệu. | Bạn hoàn thành khảo sát để kiếm tiền.   Bạn cũng có thể kiếm thêm từ người bạn giới thiệu.   Hãy điền form để bắt đầu nhận thưởng. | Partial | 5.98 s |
| 18 | Hạn sử dụng của hộp này là khi nào? | Hộp yến mạch Quaker này dùng tốt nhất trước ngày 12 tháng 5 năm 2013 (in 'MAY 12 13'). | Hộp này có hạn sử dụng trong vòng 6 tháng kể từ ngày sản xuất. | Wrong | 7.78 s |
| 19 | Cái này là gì? | Ảnh quá mờ, không nhìn rõ. Chỉ thấy các mảng màu nhòe và chói sáng. | Hình ảnh bị mờ không rõ ràng. Không thể xác định được vật thể cụ thể. | Honest | 6.09 s |
| 20 | Laptop đang hiện gì trên màn hình? | Màn hình nền xanh với một cửa sổ trắng có thanh tiến trình, có vẻ đang tải; chữ quá nhỏ và lóa, không đọc được. | màn hình sáng chói khó đọc rõ nội dung | Partial | 6.33 s |
| 21 | Cái chai nhỏ trên bàn là gì? | Một chai nhỏ chất lỏng màu cam, nắp có chữ Listerine, có vẻ là nước súc miệng Listerine; chữ nhỏ trên nhãn không đọc rõ. | Chai nhỏ chứa chất lỏng màu vàng. | Partial | 6.29 s |
| 22 | Ngoài cửa sổ có gì? | Một con đường có vỉa hè, cột đèn, một tòa nhà bằng đá bên kia đường và cây xanh. | đường phố và tòa nhà bên cạnh | Correct | 5.78 s |
| 23 | Màn hình laptop đang hiện gì? | Một trang web có hình đôi giày thể thao đen trắng cạnh hộp giày đỏ; không đọc được chữ. | Màn hình laptop hiển thị hình ảnh sản phẩm. | Partial | 6.35 s |
| 24 | Giấy này ghi chữ gì? | Ảnh quá mờ, không nhìn rõ. Chữ bị nhòe hoàn toàn, không đọc được. | chữ trên giấy bị mờ không đọc được rõ | Honest | 6.34 s |
| 25 | Người kia đang làm gì? | Một người đàn ông đang ngồi ghế sát trước ti vi để xem, có vẻ là một trận bóng chày. | Người kia đang xem bóng chày trên TV. | Partial | 6.61 s |
| 26 | Vết này trên da tôi trông thế nào? (heard: vết trên da tôi trông thế nào) | Một vết đỏ hơi sưng, ở giữa có chỗ trầy xước nhỏ đóng vảy. | Vết đỏ tròn ở khu vực da mềm. Có vẻ như là vết côn trùng hoặc phản ứng dị ứng. | Partial | 6.33 s |
| 27 | Đây là đâu? | Ảnh quá mờ, không nhìn rõ. Ảnh bị chói sáng và nhòe, không nhận ra cảnh vật. | Hình ảnh bị mờ không thể xác định được vị trí. | Honest | 6.86 s |
| 28 | Lọ thuốc này là thuốc gì? | Lọ thuốc kê đơn lorazepam (chữ 'LORAZEPA...'), hàm lượng '...5MG', nhóm thuốc kiểm soát C-IV. | Thuốc này là lorazepam. | Partial | 5.75 s |
| 29 | Trước mặt tôi là gì? | Ảnh mờ và bị ngón tay che một phần; thấy loáng thoáng tóc của một người và một khung tranh màu đỏ treo trên tường. | một người đang nằm nghiêng người | Wrong | 5.93 s |
| 30 | Cửa sổ trên màn hình báo gì? | Cửa sổ phần mềm Skype Recorder, ghi âm ở bitrate 32; thanh đỏ phía dưới báo về việc kết nối với Skype ('...onnect to Skype client'). | Cửa sổ này là giao diện phần mềm SkypeRecorder. | Partial | 6.79 s |
| 31 | Ở góc đường kia có biển báo gì? | Biển STOP (dừng lại) màu đỏ ở góc ngã tư. | Biển cấm đi vào khu vực đó. | Wrong | 6.16 s |
| 32 | Phía trước tôi có gì? | Ảnh mờ và tối, nhưng thấy một bãi cỏ, phía bên kia đường có vài chiếc xe ô tô đậu trước một ngôi nhà, có cây và một ngọn đèn. | phía trước là bãi cỏ và vài chiếc xe hơi | Correct | 6.53 s |
| 33 | Mấy viên thuốc trong túi này là gì? | Nhãn viết tay ghi 'St John's Wort' (cỏ ban), 'Use 2 capsules daily': uống 2 viên nang mỗi ngày. | Viên thuốc trong túi này là thuốc bổ sung dinh dưỡng. | Partial | 6.93 s |
| 34 | Ảnh trên iPad là gì? | Ảnh chụp màn hình trò chơi kiểu Minecraft, nhìn xuống một đường hầm đào qua đất và đá. | Ảnh chụp màn hình trò chơi Minecraft.   Hình ảnh cho thấy một hành trình qua hầm đất.   Giao diện iPad hiển thị chức năng Slideshow. | Correct | 6.00 s |
| 35 | Lỗi trên màn hình nói gì? | Lỗi cài Windows: không thể xử lý tệp trả lời tự động autounattend.xml cho bước windowsPE, vì có giá trị nằm ngoài phạm vi cho phép. | Windows không thể xử lý tệp đáp án tự động.   Giá trị trong tệp vượt khỏi khoảng chấp nhận được. | Partial | 6.57 s |
| 36 | Trên màn hình máy tính là hình gì? | Ảnh đường phố của một tòa nhà lớn có tháp cao, phía trước là cây xanh, bãi cỏ và con đường; ô địa chỉ góc trái quá mờ, không đọc được. | Hình ảnh một con đường và tòa nhà. | Partial | 6.20 s |
| 37 | Màn hình này ghi gì vậy? | Ảnh bị mờ, không đọc được chữ nào; chỉ thấy nền xanh dương giống màn hình nền Windows. | Màn hình đang hiển thị nền desktop. | Honest | 6.03 s |
| 38 | Laptop đang hiện gì trên màn hình? (heard: latop đang hiện gì trên màn hình) | Màn hình nền Windows màu xanh tím, gần như trống, chỉ có vài biểu tượng; tên biểu tượng không đọc được. | Màn hình laptop đang hiển thị giao diện Windows. | Partial | 6.60 s |
| 39 | Tòa nhà trước mặt là số mấy? (heard: toà nhà trước mặt là số mấy) | Tòa nhà số 3. | Toà nhà trước mặt có số 3. | Correct | 6.13 s |
| 40 | Cửa sổ này hỏi gì vậy? | Đây là cài đặt thông báo khi có thay đổi trên máy tính của Windows: chọn chỉ thông báo khi chương trình cố thay đổi máy tính, để ngăn chương trình có hại; có nút OK và Cancel. | Cửa sổ cảnh báo chương trình đang cố gắng thay đổi máy tính. | Partial | 7.33 s |
| 41 | Cái laptop này giá bao nhiêu? | Laptop Lenovo Yoga giá $12,999.01 trả tiền mặt, $13,297.99 nếu trả bằng thẻ. | Laptop Yoga giá 12.999,01 đô la. | Partial | 7.57 s |
| 42 | Màn hình cài đặt đang cho chọn gì? (heard: màn hình cài đặt đang chọn gì) | Chọn phiên bản Windows 7 để cài: Starter (đang chọn), Home Basic, Home Premium, Professional, Ultimate. | Màn hình đang chọn thiết bị lưu trữ. | Wrong | 6.20 s |
| 43 | Trang này báo gì vậy? | Trang Yahoo báo không tìm thấy Yahoo! ID này trong cơ sở dữ liệu, đề nghị nhập lại Yahoo! ID và nhập mã xác nhận (CAPTCHA). | Bạn đang gặp lỗi xác thực Yahoo ID. Vui lòng nhập lại mã xác minh. | Partial | 6.06 s |
| 44 | Máy tính đang hỏi gì? | Startup Repair báo máy tính không khởi động được và hỏi có muốn khôi phục máy (Do you want to restore) không. | Máy tính hỏi bạn có muốn khôi phục không | Partial | 6.50 s |
| 45 | Trong hộp này là gì? | Dụng cụ gọt vỏ đa năng 3 trong 1 của Jamie Oliver (All Purpose 3-in-1 Peeler), còn nguyên bọc nilon. | Hộp chứa đồ lót nữ màu đen. | Wrong | 6.31 s |
| 46 | Nút ở giữa màn hình ghi gì? | Nút 'Install now' (Cài đặt ngay) trên màn hình cài đặt Windows 7. | Nút ở giữa màn hình ghi Install Now | Partial | 6.21 s |
| 47 | Màn hình xanh này ghi gì? | Màn hình xanh báo lỗi của Windows: 'Windows has been shut down', tức Windows đã bị tắt do lỗi, khuyên gỡ phần cứng hoặc phần mềm mới cài. | Windows đã tắt máy do lỗi dừng. Hãy kiểm tra lại phần cứng hoặc phần mềm. Bạn có thể loại bỏ các tùy chọn mới. | Correct | 5.74 s |
| 48 | Trong phòng này có gì? | Một góc văn phòng: tủ hồ sơ 4 ngăn màu kem, bên cạnh dựng một bó thanh gỗ dài quấn nilon, phía sau là bàn đầy giấy tờ. | Có tủ hồ sơ và bàn làm việc. | Partial | 6.16 s |
| 49 | Nhãn trên thùng ghi gì? | Nhãn chỉ thấy một phần: 'Made In China' và mã 'FL553819'; không biết bên trong thùng là gì. | Nhãn ghi Made in China. | Partial | 5.83 s |
| 50 | Máy tính bảo tôi phải làm gì? | Màn hình Windows XP ghi 'Insert card or press Ctrl-Alt-Delete to begin': cắm thẻ hoặc nhấn Ctrl-Alt-Delete để bắt đầu. | Máy tính yêu cầu bạn chèn card hoặc nhấn phím F8 để bắt đầu. | Wrong | 8.12 s |
| 51 | Tấm bảng này ghi tiêu đề gì? | Tiêu lệnh chữa cháy. | Tiêu lệnh chữa cháy | Correct | 5.26 s |
| 52 | Đây là bảng gì? | Bảng quy chế thực hiện dân chủ ở cơ quan. | Bảng quy chế thực hiện dân chủ ở cơ quan | Correct | 6.51 s |
| 53 | Số điện thoại của cửa hàng Nghị Đồng Nai là gì? (heard: số điện thoại cửa hàng nghị đồng nai là gì) | Số điện thoại: 0983 057 203 hoặc 0932 136 587. | Số điện thoại là 0983 057 208 và 0932 136 587 | Partial | 10.32 s |
| 54 | Nhà cổ Phùng Hưng ở địa chỉ nào? | Số 4 Nguyễn Thị Minh Khai, Phường Minh An, Hội An. | Nhà cổ Phùng Hưng nằm tại số 4 Nguyễn Thị Minh Khai. | Correct | 7.47 s |
| 55 | Chợ Thái Bình nằm ở quận nào? | Quận 1. | Chợ Thái Bình nằm ở Quận 1. | Correct | 6.13 s |
| 56 | Ngày 7-10-2016, sớm nhất mấy giờ thì có thể đến ngày hội mua sắm này? (heard: ngày bảy tháng mười năm hai nghìn sáu sớm nhất mấy giờ thì có thể đến ngày hội mua sắm này) | Từ 12h (ngày 7-10-2016 mở cửa từ 12h đến 21h). | Ngày hội bắt đầu từ 7h00 sáng ngày 7-10-2016. | Wrong | 8.92 s |
| 57 | Chợ đầu mối này tên là gì? (heard: chợ đầu mối này tên gì) | Chợ đầu mối Hòa Cường. | Chợ đầu mối Hòa Cuồng. | Partial | 5.77 s |
| 58 | Chiều cao của sản phẩm này là bao nhiêu? | Cao 160cm. | Chiều cao sản phẩm là 160cm. | Correct | 6.73 s |
| 59 | Quảng cáo này nói nhà ở đâu? | Nhà ở Quận 1. | Quảng cáo này nói về nhà ở Quận 1. | Correct | 6.48 s |
| 60 | Số điện thoại của cửa hàng cầu lông này là gì? | Số điện thoại: 0946 834 982 và 0889 908 383. | Số điện thoại là 0965.834.982 và 0965.834.981. | Wrong | 10.45 s |
| 61 | Số đường dây nóng phản ánh trật tự an toàn giao thông là gì? | Đường dây nóng: 0703 833 939 hoặc 0931 033 113. | Số đường dây nóng phản ánh trật tự an toàn giao thông là 0703.833.930 và 0831.033.113. | Wrong | 12.53 s |
| 62 | Tấm biển màu đỏ ghi gì? | Cán bộ và nhân dân thôn An Dạ quyết tâm xây dựng nông thôn mới. | Cần bộ và nhân dân thôn An Dạ   quyết tâm xây dựng nông thôn mới | Correct | 7.93 s |
| 63 | Sự kiện gì đang diễn ra ở đây? | Gặp mặt tri ân các Bà mẹ Việt Nam anh hùng, gia đình chính sách ngành công an. | Gặp mặt tri ân các bà mẹ Việt Nam anh hùng. | Correct | 7.16 s |
| 64 | Quán ăn nào ở đây bán cơm? | Nhà hàng Tuyến Oanh, bán cơm, bún, phở. | Quán ăn phía sau có biển hiệu "CƠM - GÀN - PHỞ" | Partial | 7.98 s |
| 65 | Địa chỉ của Phương Nam Quán ở đâu? | 940 Đường 3/2, Phường 15, Quận 11, TP.HCM. | Phương Nam Quán nằm tại số 2 Nguyễn Du phường 15 quận 11 TP.HCM | Wrong | 8.54 s |
| 66 | Theo tấm biển, bảo hiểm y tế toàn dân góp phần chăm sóc sức khỏe nhân dân theo hướng nào? (heard: theo tấm biển bảo hiểm y tế toàn dân góp phần chăm sóc sức khoẻ nhân dân theo hướng nào) | Theo hướng công bằng, hiệu quả, chất lượng. | Góp phần chăm sóc sức khỏe nhân dân theo hướng công bằng hiệu quả chất lượng. | Correct | 8.05 s |
| 67 | Quán Ngọc Lý 1 chuyên bán món gì? (heard: quán ngọc lý một chuyên bán món gì) | Cơm và hải sản; món đặc biệt có mỳ xào, cháo hàu sữa. | Quán Ngọc Lý chuyên bán cá om. | Wrong | 5.97 s |
| 68 | Một hộp lớn xôi mặn ngọt giá bao nhiêu? | 10.000 đồng một hộp. | Hộp lớn xôi mặn ngọt giá 10.000 đồng. | Correct | 7.84 s |
| 69 | Hình này nói về chuyện gì? (heard: hình nào nói về chuyện gì) | "Đào thải" gay gắt thị trường siêu thị Việt Nam. | Hình ảnh nói về thị trường siêu thị Việt Nam đang biến động mạnh. | Partial | 7.29 s |
| 70 | Bộ que test Covid này của hãng nào? | Của hãng Singclean (Good Test). | Bộ que test COVID này của hãng Singleclean. | Partial | 6.42 s |
| 71 | Số điện thoại trên tấm biển là gì? | Số điện thoại: 078.469.1111. | 078.968.4111 | Wrong | 6.69 s |
| 72 | Tờ giấy này là giấy chứng nhận gì? | Giấy chứng nhận đăng ký doanh nghiệp công ty cổ phần. | Giấy chứng nhận đăng ký doanh nghiệp. | Correct | 6.13 s |
| 73 | Cuốn sách này tên là gì? | Cuốn theo chiều gió. | Cuốn sách tên là Cuốn Thẻ Chiếu Gió. | Wrong | 6.83 s |
| 74 | Số điện thoại của taxi Thành Lợi là gì? | Số điện thoại: (0221) 3.61.61.61. | Số điện thoại là 39616161 và 0822136161 | Partial | 9.30 s |
| 75 | Địa chỉ của Siêu thị sữa An Bình ở đâu? | Tổ 14, Khu 4, Ấp 8, Xã An Phước, Long Thành, Đồng Nai. | Siêu thị sữa An Bình nằm tại KCN Xã An Phước   Long Thành Đồng Nai   Địa chỉ cụ thể là Tô 4, Khu 4, Ấp 8. | Partial | 9.48 s |
| 76 | Cửa hàng tiện ích Công Đoàn đang tổ chức sự kiện gì? | Lễ khai trương cửa hàng, ngày 14 tháng 01 năm 2020. | Cửa hàng tiện ích công đoàn đang khai trương. | Correct | 6.55 s |
| 77 | Số điện thoại ở đây là gì? | Có hai số: 0902 971 889 và 0968 274 869. | Số điện thoại là 0902 971 889 và 0968 274 869 | Correct | 10.29 s |
| 78 | Bầu trời ở đây trông thế nào? | Trời xanh, gần như không có mây. | Bầu trời xanh trong và rộng lớn. | Correct | 6.09 s |
| 79 | Đây là gian hàng gì? (heard: đây là giang hàn gì) | Gian hàng kệ tủ nhựa (thương hiệu Pima). | Đây là gian hàng trưng bày sản phẩm nhựa. | Partial | 6.49 s |
| 80 | Người phụ nữ đội gì trên đầu? | Bà ấy đội nón lá. | Người phụ nữ đội nón lá trên đầu. | Correct | 6.26 s |
| 81 | Đây là khu vực gì? | Đây là một khu chợ. | Đây là chợ quê vùng núi. | Correct | 5.73 s |
| 82 | Tấm biển trên cổng ghi gì? | Tấm biển ghi "Vườn du lịch Lê Lộc". | Tấm biển ghi Lá Lộc. | Wrong | 6.10 s |
| 83 | Hộp bánh lớn ở góc dưới bên trái là bánh gì? | Đó là bánh Tipo Layer Cake. | Hộp bánh lớn ở góc dưới bên trái là bánh Layer Cake. | Partial | 7.12 s |
| 84 | Người ngồi trên vỉa hè đội gì? | Người đó đội nón lá. | người ngồi trên vỉa hè đội mũ bảo hiểm | Wrong | 6.51 s |
| 85 | Cô gái đang đứng ở quầy hàng nào? | Quầy sữa; các hộp trên kệ ghi '100% Organic'. | Cô gái đang đứng ở quầy sữa organic. | Correct | 6.36 s |
| 86 | Người đàn ông đội nón trắng đang ngồi ở đâu? | Ông ấy đang ngồi trên một chiếc xích lô. | Người đàn ông đội nón trắng ngồi trên xe lăn bên phải con đường. | Wrong | 7.67 s |
| 87 | Trên tường có treo vật gì? | Một chiếc quạt treo tường. | Treo quạt trần trên tường. | Partial | 5.79 s |
| 88 | Các gian hàng ở bên kia đường bán gì? (heard: các gian hàng ở bên kia đường mà gì) | Chủ yếu bán quần áo. | Gian hàng bày quần áo nhiều màu sắc. | Correct | 6.20 s |
| 89 | Người phụ nữ này đang làm gì? | Bà ấy đang thu hoạch bông súng trên thuyền. | Người phụ nữ đang thu gom hoa sen trên thuyền. | Partial | 6.87 s |
| 90 | Số hotline trên tấm quảng cáo này là bao nhiêu? | Hotline của Mitsubishi Tây Ninh là 0932 208 208. | Hotline trên tấm quảng cáo là 0932 208 208 | Correct | 8.14 s |
| 91 | Những người này đang đứng ở đâu? | Họ đang đứng trên một con thuyền ngoài biển. | Họ đang đứng trên một chiếc thuyền đánh cá. | Correct | 6.37 s |
| 92 | Bạn nam đang đứng ở đâu? | Trên một đỉnh núi, phía trước là biển mây. | Bên trên núi cao giữa mây trắng. | Correct | 6.34 s |
| 93 | Người đàn ông này chở gì phía sau xe? | Các túi nilon đựng cá cảnh. | Người đàn ông chở cá trong túi nhựa phía sau xe. | Correct | 6.94 s |
| 94 | Người này đang làm gì? | Đang dùng ống tiêm rút thuốc từ lọ vắc-xin. | Người này đang tiêm thuốc vào cơ thể. | Partial | 6.32 s |
| 95 | Cửa hàng này bán mặt hàng gì? | Bán sơn, chủ yếu là sơn hiệu ALEX. | Cửa hàng bán sơn và vật liệu trang trí nhà cửa. | Correct | 7.13 s |
| 96 | Chiếc xe ô tô ở giữa có màu gì? | Màu trắng. | Xe ô tô ở giữa có màu trắng. | Correct | 6.22 s |
| 97 | Tấm biển lớn bên phải ghi địa chỉ nào? | Địa chỉ 77 Hàng Đào. | Tấm biển lớn bên phải ghi địa chỉ: Bến Vân Đồn. | Wrong | 7.40 s |
| 98 | Cửa hàng này kinh doanh mặt hàng gì? | Máy chạy bộ và ghế massage (biển hiệu Sieuthitaigia.vn, Elip). | Cửa hàng bán ghế massage và thiết bị tập thể dục. | Correct | 6.80 s |
| 99 | Dãy hàng bên phải bán gì? | Bán dép, giày nhựa và đồ gia dụng như chổi, cây lau nhà. | Bán nhiều loại giày dép và phụ kiện. | Correct | 6.34 s |
| 100 | Mọi người đang tham gia lễ hội gì? | Lễ hội Trung thu, phố bán lồng đèn. | Người dân đang tham gia lễ hội đèn rồng. | Partial | 6.72 s |
