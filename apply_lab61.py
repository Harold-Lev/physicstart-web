"""Local v6.0 → 6.1 upgrade. Extract the update outside the repository."""
from pathlib import Path
import argparse
import hashlib
import re
import ast
import os
import tempfile

HERE = Path(__file__).resolve().parent
OLD_DRAW = 'b4d572afee4d4a65a9f71b709dbf6e5bc38ad4e585c5aeb8da42c05e79107004'
# Paths are fixed at build time. Check the v6.0 input and the v6.1 output.
FILES = {'PROGRESS.md': ('4e33cd4a97a2a4b54542afb055f6115e7dc63fe0a4d8b3dbb4dc7925ba0dfd99', 'cc9e249daf3c5949d113438bfc157897fb05a0faec421b6d1b2d1061b79b54dc'),
 'health.py': ('b76911669158d2b3bc0b4cc70d845142edb5df73da01c7e3b3f3553ecbdf4f7d', '822e05c0dd46060893110dfe61142ad043e4e97d3d52524e27b6e3c40ede76f0'),
 'lab60/__init__.py': ('ae8f758983bfb04ecef60e061b9c5eedc5d4015b8ef82ad9d63fd74baddb428b', 'ea598aa1efd4d76fefb6cc40623e796401d63c7df05cc322ca476282e1b13616'),
 'lab60/app.mjs': ('542c304d1d2cd024e828181a47c16cec8f34086d7ab5272d5843fef850f7617d', '583d4720da3aa0044e3464dd43236418774c77516706aab647bc6d949eafe8c1'),
 'lab60/approved.py': (None, '61d66eef842db6a97d9947965872d231d106f253181fc30b1ae751ea1f99bb40'),
 'lab60/art.mjs': (None, 'effe0837359253fd8093a4038da47966eff48e17135c78a82d47d11df7c5267c'),
 'lab60/art61/00193ccb460b4fe3.png': (None, '00193ccb460b4fe30b1dc969353806c330d5321e60e8aa87c6907284eb4c26ec'),
 'lab60/art61/00b09e33749e2b44.png': (None, '00b09e33749e2b445e43226efba59888ddc0a636fe7a705305a2795f558b0f81'),
 'lab60/art61/067037dead26c068.png': (None, '067037dead26c0684f807db7dac44809425631cc9c14e1f2a27cdfa6d189f0ed'),
 'lab60/art61/06d1e40b17b60352.png': (None, '06d1e40b17b60352276d3a4c0fab5812f9322667e9b01f3c356e2f84392f57d2'),
 'lab60/art61/0753793a502aa7e8.png': (None, '0753793a502aa7e896f8acc732e0e7cb6757de8b3e01b9b1dcc02b5291914168'),
 'lab60/art61/07d0ab09acd0b001.png': (None, '07d0ab09acd0b001ed4efd8281ab3a5c8a732cfb40630ac4c0bcc286c665011e'),
 'lab60/art61/07db330186673422.png': (None, '07db330186673422432b048fd2ccc06f24e586b817258cdffb88743b0df86603'),
 'lab60/art61/08ee388848a668f9.png': (None, '08ee388848a668f96469789dfd96bc40a778498337658d32d46849565090d41a'),
 'lab60/art61/09bd8c229525c7ed.png': (None, '09bd8c229525c7ed4d0f9da5400f05970bbbd35876240927d04f8ff710e1e9c1'),
 'lab60/art61/0a0083e0ac192922.png': (None, '0a0083e0ac19292243491f8977e263c6d8d68a114977e72f3b5b7f859d62a4cc'),
 'lab60/art61/0b32d13dd44d594d.png': (None, '0b32d13dd44d594d4b7db6e110880288882d088ae8850a76415e81fd8e4a087b'),
 'lab60/art61/0b5206ad519f8c32.png': (None, '0b5206ad519f8c32d4b3b73e0d54d6168c5272cd09f383acb7c29833c2715661'),
 'lab60/art61/0b9791e46e694ccb.png': (None, '0b9791e46e694ccb8bf78ea0400238237a3bd7c0835273e2e6a29cb9db19a835'),
 'lab60/art61/0c7f34cbbe5e7005.png': (None, '0c7f34cbbe5e700512d7f934cb4e434e6169ccf625ef7d7e25a7826081922e56'),
 'lab60/art61/0c81027c0983118a.png': (None, '0c81027c0983118ae3ab9e033d7c7746faec6b59289fcb876a656e1edd2a0513'),
 'lab60/art61/0d70c8cf45b3798b.png': (None, '0d70c8cf45b3798b94ec2919da26054a5f413139cb481cbab712cc27f39aa725'),
 'lab60/art61/0edac847b18f5d0f.png': (None, '0edac847b18f5d0f61fbbb71b9ac3282677387086db576459ecaf202c8f3e74c'),
 'lab60/art61/10c8f9111acf934d.png': (None, '10c8f9111acf934d7d829161678d3fadf7afd9dd57758af7962ba3c08c2785ed'),
 'lab60/art61/126eed77202c76ba.png': (None, '126eed77202c76ba71c81e7e8f8dc4602c7e1a5c18d3cac580bc5f080ec89894'),
 'lab60/art61/12ca266360ce5974.png': (None, '12ca266360ce597483d5a1a2f20fbfc19d63206db7e95d8fa3d6ef6e913f799f'),
 'lab60/art61/13b3624e291b9474.png': (None, '13b3624e291b94745f36b3ca7b6ff278452899ffc74deb25bbad77088eec8618'),
 'lab60/art61/147b210f5db51693.png': (None, '147b210f5db51693193eac2ef45a559687d51b11d42b5f5be1b741aa10137732'),
 'lab60/art61/184641c8df061484.png': (None, '184641c8df0614848fc0bce2c0e8da01d152848b616af37db87ddd8dbe9bffc8'),
 'lab60/art61/1a47adb90e445600.png': (None, '1a47adb90e4456000e965bf15d507f2b3bd53423a529e112371629f88fdc6e0c'),
 'lab60/art61/1a4c3ac8225f24a0.png': (None, '1a4c3ac8225f24a07857e90cf10bbb5dc8ba78b4b5f7637a53a99a8539eb83f5'),
 'lab60/art61/1ab8116273233e55.png': (None, '1ab8116273233e55ad94287e05abdd65922d0cc6b8bf7af63f377526e7d12c2b'),
 'lab60/art61/1ae2f86926d275f3.png': (None, '1ae2f86926d275f38c1b8a3f7bbb0e5fbe0dca26f6e92ceb3e601329313ab114'),
 'lab60/art61/1ba2c30edf6c5e90.png': (None, '1ba2c30edf6c5e90a41cdc674b8bd7e9232f7c1052c86689ca44e458430991d7'),
 'lab60/art61/1c55215c2d336a8a.png': (None, '1c55215c2d336a8a642777c4ef2fdd653fd81a8858543b634b1abcf7606d3966'),
 'lab60/art61/1ddac4686f702633.png': (None, '1ddac4686f70263357f256cec962445abe1a92859dfc870d3601d2f3cd516c57'),
 'lab60/art61/2093263600d44e68.png': (None, '2093263600d44e68607c7bcc6deb8546a71bee2018d41b208e069e9ad6f9b655'),
 'lab60/art61/20935c18eccbe615.png': (None, '20935c18eccbe615c2ac3ebd12ad5ca78b0293d99cf8232a6c84d85309ec05c9'),
 'lab60/art61/20b9c0e6ca42a3d4.png': (None, '20b9c0e6ca42a3d49245820c56905e9173a3a51ce6eab337e9c82849ba1c689f'),
 'lab60/art61/226bb726c4f75116.png': (None, '226bb726c4f751169c51954a4cf2c858bbecf263f49ed319e7e1053c03a16d9e'),
 'lab60/art61/2293c1fa0d7c2b25.png': (None, '2293c1fa0d7c2b2588d11ace3303172608ab19ca1f545b8eea73a2f91d10262c'),
 'lab60/art61/22dd2318b258b7fc.png': (None, '22dd2318b258b7fc4f190ff4e235614e680d5e4f0fff86c234971d14c7e0561d'),
 'lab60/art61/23b6b3cfe59fcb20.png': (None, '23b6b3cfe59fcb20a06216603049d115ca6b725d05ee6f85785e079d6ead9061'),
 'lab60/art61/23e32b916e495dd4.png': (None, '23e32b916e495dd4f055f37fb796f78d2b1b497eb8bdbeda28d5f4d34afee87e'),
 'lab60/art61/24e37506255b4fa5.png': (None, '24e37506255b4fa55eb1aab7adb06cd608f611c569aafc8df351ec9fc2056fc4'),
 'lab60/art61/27be3dd941d557fd.png': (None, '27be3dd941d557fd73da3c4e0d47eebcc1e2b4df733fd320aff966e3a575c0f9'),
 'lab60/art61/286d9f0d67852f01.png': (None, '286d9f0d67852f01a222ad3a4adbc82d892fbc849ac864013e212e21f650df27'),
 'lab60/art61/28f0c3cee4d4ec18.png': (None, '28f0c3cee4d4ec18a2f40b3a0b3b7c56d0dca78946faa90e0083d7e76a64bd2a'),
 'lab60/art61/2924fb71400bf841.png': (None, '2924fb71400bf841abad0e84793ac943f4b3645d9071b0dacb247c816593199b'),
 'lab60/art61/29f41c020dcf4c32.png': (None, '29f41c020dcf4c324aac8435e31d382ad5da287be912392f6dadbb83057e0da0'),
 'lab60/art61/2b554a1db72bab26.png': (None, '2b554a1db72bab26734b56501c3854878cb07756acd4c403d08730a3c6bace86'),
 'lab60/art61/2d100862cc618c0d.png': (None, '2d100862cc618c0d7758815959c20d0412bd3f16a1e796fa4a43633b15ffa9cf'),
 'lab60/art61/2debf1c9826241fc.png': (None, '2debf1c9826241fcc4294d206e7cd90aa3f3ea89857a5fe78c1e23ba2e8a2bc1'),
 'lab60/art61/2eeab5580f9fdf5e.png': (None, '2eeab5580f9fdf5eafad697bfb908e12964359c09017bbd314934248464cf94a'),
 'lab60/art61/2f2f801b50bc6cdc.png': (None, '2f2f801b50bc6cdc0fc29a9b606561fed2d7af6cc97164f835b543c1874371bd'),
 'lab60/art61/2f6f21dcb0513b12.png': (None, '2f6f21dcb0513b1259ada1d600502162f5af5c7ab9141606115e1a82d8d7b23c'),
 'lab60/art61/2fcff6ac73b51b85.png': (None, '2fcff6ac73b51b85c8ca8634df3474d92ccd2ed58d1866118bd6df28d1c26de7'),
 'lab60/art61/3007c0e93b9a74b5.png': (None, '3007c0e93b9a74b50c89c24831bda0d10fb18e159d2b70155aa646bb773238b2'),
 'lab60/art61/352e96be8fa9e1e4.png': (None, '352e96be8fa9e1e4ab264d025ea3547a2522c214492115b9724e0e0967c73f36'),
 'lab60/art61/35389cfa581a2551.png': (None, '35389cfa581a2551bd03d3f21a9398533abc2c899735fa1cdf6951d5881f6a56'),
 'lab60/art61/372ecc4b88afb088.png': (None, '372ecc4b88afb088456ad69ccdc104ad7ef725e818aa456c565137d3fc1b75b2'),
 'lab60/art61/37dc33033e19e851.png': (None, '37dc33033e19e8517dec3bd5fdd20bce2dc9c380e63d94c26ae7630b48d55192'),
 'lab60/art61/37fe9bdb2f2ac0ef.png': (None, '37fe9bdb2f2ac0ef60f327a3107461c4acec1e0c3dd213faeeddaae136562046'),
 'lab60/art61/3938d51a8ac71d47.png': (None, '3938d51a8ac71d4723cd38feeeee2c3eaf87d02f971feae7b937e474dfa981b9'),
 'lab60/art61/3a9d7ece22165593.png': (None, '3a9d7ece22165593f6fae954bfb42bab785ded2efedd9b667ff151522573a926'),
 'lab60/art61/3c3b0b4d51f2328b.png': (None, '3c3b0b4d51f2328bc35766084265ce1d5f91cf14e629626ec5fdb8ae5f1f2df6'),
 'lab60/art61/3d0889aa4124b0ea.png': (None, '3d0889aa4124b0eaa3abad1a18dfbda78af4fb0545cb45673c7023d927c462f1'),
 'lab60/art61/3e3b45d1cd9e84b3.png': (None, '3e3b45d1cd9e84b3d0c13179f987badf50480e78a7a0e3945126969eb93288fc'),
 'lab60/art61/402c2922db6e47e3.png': (None, '402c2922db6e47e33f916ce1f43ab66e9c4162890ea5274dde753c9c5c33fa2e'),
 'lab60/art61/40fcb2e404a19909.png': (None, '40fcb2e404a19909a7ee3750ea8e64fa5040d8fcadb4b554f7d0bec1a2d96cf0'),
 'lab60/art61/41e39d85f027f567.png': (None, '41e39d85f027f567b602cf2bfef6b91627b3d6322818bb48453f9a7250880eb0'),
 'lab60/art61/42a953dde1ef2ef4.png': (None, '42a953dde1ef2ef401aad95e3938e16d1c6793c1edb823dd1b38508acbf51a04'),
 'lab60/art61/436348e4a7a9c893.png': (None, '436348e4a7a9c893e6c780c44bbaf06fdcbdf1bf04389e7792a0299451a11725'),
 'lab60/art61/458cb777afd30d29.png': (None, '458cb777afd30d2927f17b0299fd028544a087e1a0b1db5789917e8000773511'),
 'lab60/art61/46a6d1805c4095ff.png': (None, '46a6d1805c4095ff3f1540f834d30d2c33ca66d15254019d1cfb5a5390ffd3ef'),
 'lab60/art61/49c772755cfe551f.png': (None, '49c772755cfe551f961b08e13408a7d35626c3cb5fa350c39d08c7fbc274a979'),
 'lab60/art61/4a940463672b9762.png': (None, '4a940463672b97623906712375d5114b8d084f30236d49612f93b43e2eb161b2'),
 'lab60/art61/4af014e9b66e1af2.png': (None, '4af014e9b66e1af20469fc6e11e756ace2f891f7857fc42db6bd01a2319b1659'),
 'lab60/art61/4b71a593189fde96.png': (None, '4b71a593189fde969ef89310f3e0035e6ef6fc8fc8438540fa0a77eeb5fb73a7'),
 'lab60/art61/4d14541ce0d3fe71.png': (None, '4d14541ce0d3fe710abc0ea04cc69f326760bccbe0edc50328082c7182154361'),
 'lab60/art61/4ea5f6031d7f5c45.png': (None, '4ea5f6031d7f5c455878560521480c815e647873714104a8a12542e7edec6c68'),
 'lab60/art61/4f75369d688d8fe5.png': (None, '4f75369d688d8fe5be728d11d3f1144e5f7e3396f8585d8f5a1f954594c278d3'),
 'lab60/art61/511be87256df5d3d.png': (None, '511be87256df5d3d9fee418139125c33988ec08c6a34367791b5d67e39ef23b2'),
 'lab60/art61/52be11c80a634c89.png': (None, '52be11c80a634c89d26cdfa31a32d577804f65d01069f4e73154139db012621f'),
 'lab60/art61/53b465586f2f2028.png': (None, '53b465586f2f20283f9f45461e29e4e38ec3aae1196ed9089d6873d0b5b561ea'),
 'lab60/art61/550b144f6770dc88.png': (None, '550b144f6770dc88c0dff56a247cc3e5b41d85623b94eeb0f6cfebc4271f8d05'),
 'lab60/art61/58ac7342a7066442.png': (None, '58ac7342a70664429e94ea3ee2d67950689c49f2bc9eb32337943285684c0a5e'),
 'lab60/art61/5a7c276acfa4a5f1.png': (None, '5a7c276acfa4a5f152dba1bec4f8620038ea2f3c1dee757e80eb3dca93c164e0'),
 'lab60/art61/5af6f5d47da954e6.png': (None, '5af6f5d47da954e6acaf925b87372403e1ccf526c024ddd5fb7228fd8754588f'),
 'lab60/art61/5ba9978542746213.png': (None, '5ba997854274621336fbd32c27119977ae727ea2716321e8f5ab9521e1ea64c3'),
 'lab60/art61/5c0ec709bf8d44de.png': (None, '5c0ec709bf8d44de64a300e5e745058e6d9cfc5d2e2fe1a8650adf4404fbee2e'),
 'lab60/art61/5d85e72a25303dfc.png': (None, '5d85e72a25303dfc844269d1602e64b99a83d8326088f4bd47904b59e20d6b4e'),
 'lab60/art61/5f0a466153a88245.png': (None, '5f0a466153a88245f48f674030f9ccce0e90c829224576a2feed83fd02d4cda6'),
 'lab60/art61/5f331bf6c3ddac24.png': (None, '5f331bf6c3ddac24d8021dcdb832d78f807aa228d357c420edf10d9ad3723c7f'),
 'lab60/art61/60637be8be6ce143.png': (None, '60637be8be6ce1431aa33777d9d01ffcf92ac01163ee7b102b4e9eeed7f02fb8'),
 'lab60/art61/612c95ef81463ec8.png': (None, '612c95ef81463ec803319604a317d19769bcf5336ed6d59e12d1d47794c33868'),
 'lab60/art61/617dbbe2238a1c0e.png': (None, '617dbbe2238a1c0e5b232e3a3c5de53bb7937dd247d685f709c3d99aa732cb9d'),
 'lab60/art61/623a4726d98b4eb9.png': (None, '623a4726d98b4eb92f4e58a981c73cb08645254d3e1c1c1342dd0a77a0c1bce3'),
 'lab60/art61/6316dd9d1a694368.png': (None, '6316dd9d1a6943680b7b986fb7d27be1d62e12babdc106c1bc2d11f5094fba12'),
 'lab60/art61/63197c063db34792.png': (None, '63197c063db34792bbf56b71f4f5ae03033d6f276da3c39ca91617de978f68ac'),
 'lab60/art61/63ada49c1ff7beac.png': (None, '63ada49c1ff7beac24b0211d02fcb79b6840a5a3f83dca30df3bde7d24687286'),
 'lab60/art61/659cbb7e24b418fb.png': (None, '659cbb7e24b418fb8965d1bba807c16bb63818d52f4ef4b2685c11b965b4a40d'),
 'lab60/art61/65da9616c98136b5.png': (None, '65da9616c98136b54784b0938feac3da31b5c5dff5e20905b6e7081426424bdc'),
 'lab60/art61/6779a6db82a06a5e.png': (None, '6779a6db82a06a5ec67c4e98ff53b84579d1faa252dd690677f972f38894b69a'),
 'lab60/art61/677fc749ca2ebf21.png': (None, '677fc749ca2ebf2147c85e3cae544eb752bf079f048c02966a505654b31948b3'),
 'lab60/art61/68e1b583b0c7759b.png': (None, '68e1b583b0c7759b7a13208e59f77b5e0572de867ce24d9ed1b883e8606a567a'),
 'lab60/art61/6ca16c0e7f6e9a0e.png': (None, '6ca16c0e7f6e9a0e57029b6bd5327c93aa7a8df4271a9377b4631eb942dc21ea'),
 'lab60/art61/6e4662b9020fd098.png': (None, '6e4662b9020fd09829a4c84eb0ae1dfb8b5fecbaa3f6d2add09504d708851491'),
 'lab60/art61/6f2c3d463f9e756a.png': (None, '6f2c3d463f9e756a474189157e02c3465d4fada7d8caea5f2d22839ee7de734e'),
 'lab60/art61/702a487dfee7b5bb.png': (None, '702a487dfee7b5bbc4414ed566bfb92075082e75cb009aa38b3301e5c6aa8744'),
 'lab60/art61/706453a13bc2c332.png': (None, '706453a13bc2c3320d8e72465798d7872602764de57452b38cf3c41aa841967e'),
 'lab60/art61/744d26e8f1a427f7.png': (None, '744d26e8f1a427f797d3459934176b60e3c3e8a293b06a38c6e245cdb637e4c4'),
 'lab60/art61/74c777ab08126f85.png': (None, '74c777ab08126f855adc13948583e627e7ff3ec2fb837a5b30d2173dd856e70b'),
 'lab60/art61/75c48e8181dc80d2.png': (None, '75c48e8181dc80d2fb4b8115abdf99780510798821f7e80ea5412eb16fbd9578'),
 'lab60/art61/796457eef937dd3f.png': (None, '796457eef937dd3f8147f34cd927523e0b17b95f1b53d77ad4ec6c94b33ea143'),
 'lab60/art61/7ac2c3918432f5a4.png': (None, '7ac2c3918432f5a44b9645fde3c7510ea9e89904a2f9c3e6089db758c2f4cb4a'),
 'lab60/art61/7bfed86a3550cc82.png': (None, '7bfed86a3550cc82e9e5bcdababd08f9ff98a15c8d68f45b08c9ca8408f45ea3'),
 'lab60/art61/7d05df6b77b1318a.png': (None, '7d05df6b77b1318acc8d00eab1b25b9ad1bc995de5a9731c3c097e5fa43093a3'),
 'lab60/art61/7d1304bb5e30827d.png': (None, '7d1304bb5e30827dbf005106c3b3ed934d42a806a5b974054a812d7ac1c45004'),
 'lab60/art61/7f61c37ea858727e.png': (None, '7f61c37ea858727ee461e540ec6646d186ba49b0fedbe6c574358001445e0880'),
 'lab60/art61/7fad2e74fd1bb472.png': (None, '7fad2e74fd1bb472feb838aa68252255c4d993fabcc26a0d41b4ca4c48e110bf'),
 'lab60/art61/7fb4e7bb9d4a6680.png': (None, '7fb4e7bb9d4a66800e0053dc5b5a3aa2d84d7074c9374475a3b3d90524acfbe1'),
 'lab60/art61/8056a3e93bf21a99.png': (None, '8056a3e93bf21a993fae81c3af0ca72c9a7212cf476fa3e3c8174d750890b2ca'),
 'lab60/art61/84ca223e38b7ee7a.png': (None, '84ca223e38b7ee7a1085a78801937c689c0876a39b4d4e9f8cc0fdebbf4238e8'),
 'lab60/art61/8534d2324d7607b2.png': (None, '8534d2324d7607b2fedac846915b9b50e7f022ab1e5dacf2999de1aaaa652640'),
 'lab60/art61/85d6bf3b8c2185aa.png': (None, '85d6bf3b8c2185aa9c0457c7ef977fa040040d5ea65302ad06c67d43f716b9ab'),
 'lab60/art61/88972fdbdbc009a8.png': (None, '88972fdbdbc009a8bc7642b57ea1dee6c6d1b6b2d4660f0623869df6fd9e6c2e'),
 'lab60/art61/8a3d004c62e4c4e3.png': (None, '8a3d004c62e4c4e3d73379b4a695022ed07607da01833face0240895312b6415'),
 'lab60/art61/8c41aeb122e5b08c.png': (None, '8c41aeb122e5b08cad3c4ff53c99107867d462b69098103eeba68e99c9ad2efe'),
 'lab60/art61/8c6f1a404abf500b.png': (None, '8c6f1a404abf500b9187cf7ae3073c7ed8526f7d9ca6ae74183c18f8f8062070'),
 'lab60/art61/8f038ecb5b02e3e2.png': (None, '8f038ecb5b02e3e294ade16da61a3798228e4dec275b8e7d9eafc592681f4ec2'),
 'lab60/art61/909998f457ca3e1f.png': (None, '909998f457ca3e1fb0890c7cf62a86a9fd584fd7260e5d652d1e7e02f800112a'),
 'lab60/art61/90f76abb88b547a5.png': (None, '90f76abb88b547a50f8678d98fe4754a4a00fae631e99dacd9c7015cc750fd97'),
 'lab60/art61/92eb8e540a5cf9e6.png': (None, '92eb8e540a5cf9e652860c36676730cdcce3641287c570e6f81cd7e9a0eac83c'),
 'lab60/art61/9451cb7ba1347733.png': (None, '9451cb7ba1347733d3dde365bcd1f11c0bb39fc8fe1687bceab774edf26713ba'),
 'lab60/art61/95046a66ba161769.png': (None, '95046a66ba161769da3bf18759923ba7b5ec784cdd53ee8b4eb53119efd19c35'),
 'lab60/art61/95fb2fab31690951.png': (None, '95fb2fab3169095191b0fba83ca41957b63b4e70ccef62ff4e9175f11ddf9404'),
 'lab60/art61/964543e3a7784f4b.png': (None, '964543e3a7784f4b77f9aac3eddaea03d01f04277e4aa91ce5f323c4146ca5bf'),
 'lab60/art61/9941c5d6762874af.png': (None, '9941c5d6762874afb1731363516bcc39015fe82c8c9befb536dbd2ff2d671d5a'),
 'lab60/art61/9a33b110925b53ee.png': (None, '9a33b110925b53ee990ef84ab743f558b9d86a38eb5c3d6e5d5d7b1d5c55308d'),
 'lab60/art61/9b6e75a92cae07ee.png': (None, '9b6e75a92cae07ee3e4be2b3656529691efa6142f2b30b511f11f07de8b1406e'),
 'lab60/art61/9bfc593ab94ed504.png': (None, '9bfc593ab94ed50461fbffbb646476a78ccc5379685e77038e75ce437d82f121'),
 'lab60/art61/9c298ac869089807.png': (None, '9c298ac8690898075db221edde0dc23a94ad99709c904b120e5e4ea349381af8'),
 'lab60/art61/9d8a218d49d8ea3e.png': (None, '9d8a218d49d8ea3e5d55fbb02851e6987ea8ffae2fb313e0da64f5045de650bb'),
 'lab60/art61/9ff57b5ce4fcd835.png': (None, '9ff57b5ce4fcd83558ad873601b3dcd0e717d7b9f856fddb2b9a46d5c01c42ea'),
 'lab60/art61/a125d771e4e3dc3d.png': (None, 'a125d771e4e3dc3d0b4c29959ef7f990795d5acfa615446d7b3ab43a846cefde'),
 'lab60/art61/a319a2aecc0f087a.png': (None, 'a319a2aecc0f087aca578ddb86dacfd01045daa4625f7161bdb2556e86bc4cff'),
 'lab60/art61/a40893e2a7ed8f91.png': (None, 'a40893e2a7ed8f910b52bfca5061efcb6ea6831b708495541bc9823891965858'),
 'lab60/art61/a505f9e454b3eb2a.png': (None, 'a505f9e454b3eb2a9de7284811296df4222e38245f11bff367441c94a330192c'),
 'lab60/art61/a528dbfdf0622b8a.png': (None, 'a528dbfdf0622b8aff3d5f9a153ceb3410878b1c535b15fa1576071c855f9b26'),
 'lab60/art61/a6c70b4919a9b438.png': (None, 'a6c70b4919a9b43893d4d27aa8efa21daccfd82009808b1b3548445284213650'),
 'lab60/art61/a811decc2e4e4d70.png': (None, 'a811decc2e4e4d70e07c59fcb90caa0a52346d14950015205895bb42785831af'),
 'lab60/art61/ade3147067f6a1d2.png': (None, 'ade3147067f6a1d215a0714759292b9f7a5b8760d8e04d0aedf7e6ba3829611d'),
 'lab60/art61/aea18d2c956fc9db.png': (None, 'aea18d2c956fc9db47a85b50b0cc215f160bc5b1629f252042522b9256559ff1'),
 'lab60/art61/b032cbc5b717b068.png': (None, 'b032cbc5b717b068c3ef03bec2a8b1331707680cb91c41688776d5c4a186aa51'),
 'lab60/art61/b1bc48b41c55377b.png': (None, 'b1bc48b41c55377b64e15276c12df920fa28c3003597bf44cebc1bc6e09c1d17'),
 'lab60/art61/b4b3603fc08da5ed.png': (None, 'b4b3603fc08da5eda49a77bd76676aaf94147fbacad1d475e3160a2c5c097f99'),
 'lab60/art61/b506b4626ac088d4.png': (None, 'b506b4626ac088d4283b4e7c4eae9ce9bfd16de1811cb7c5c721fc3fa442f787'),
 'lab60/art61/b7fbdcde126d6e9c.png': (None, 'b7fbdcde126d6e9cd74ba0294e7de01023c7cc5add820d1c2acae4b9e120772a'),
 'lab60/art61/b8a4306212f15787.png': (None, 'b8a4306212f1578773b41022294b503df7ec11466b30c8716eb1685734ec73a4'),
 'lab60/art61/ba725fdeccdfebe5.png': (None, 'ba725fdeccdfebe5ea5b10e23953497cf0861032a9e09e8670bcd550decfc875'),
 'lab60/art61/bac5d67f56f4c3ad.png': (None, 'bac5d67f56f4c3ad56cf3415ff906ba9c3497774ea82499ae0120837588b09ca'),
 'lab60/art61/bb2097644caf1b34.png': (None, 'bb2097644caf1b34712e4e379c56eb575d381c13ae09b4a997ab9a354117ab01'),
 'lab60/art61/bbeadcdca1a89b0b.png': (None, 'bbeadcdca1a89b0b8369614ea045ffa29b9592923fc07df7f17ed7894a2c4fe3'),
 'lab60/art61/bd5389cba8e1def6.png': (None, 'bd5389cba8e1def6953ba1080ce419f124f337e4a21fb9a31c1e29713052487b'),
 'lab60/art61/be4238b31c6c2386.png': (None, 'be4238b31c6c238616dd0ad89a66c754e1024906af4be0a652ff9040f95a05da'),
 'lab60/art61/bf3caf39adefd18d.png': (None, 'bf3caf39adefd18dcea329ed8efd26e14ef25427ff0bcfc66d2efbbae8c0b9cb'),
 'lab60/art61/c10e4e45cf57625f.png': (None, 'c10e4e45cf57625f869c8dd50e815046bc944f4d5f144f41fd653f6f0f33f469'),
 'lab60/art61/c27ffd6a5620d27e.png': (None, 'c27ffd6a5620d27eec0028721da80a5cbd62cc90d59909f40760ee60add345df'),
 'lab60/art61/c3ab9c8540adddeb.png': (None, 'c3ab9c8540adddeb9a639586e51478edb374ff19e56ed7e33099cb1e73d8af30'),
 'lab60/art61/c3b39a05709f364a.png': (None, 'c3b39a05709f364a2e06b40fc1703ddac94e777911462de4160751511b5bd0d4'),
 'lab60/art61/c477963344e04519.png': (None, 'c477963344e04519c8747b8ea097fef0a62f1b6f8098e006431db84f86f682e4'),
 'lab60/art61/c679aaa99e71807d.png': (None, 'c679aaa99e71807de0d3397c190760303844423dc77075747509ef7426994ebf'),
 'lab60/art61/c7df319f256022c2.png': (None, 'c7df319f256022c25f66cafe95ba1a305e09f1adfada7071d61f63178ca10719'),
 'lab60/art61/c9a5ec505138a9bd.png': (None, 'c9a5ec505138a9bd413577630f00cd67c2de26bffc85ef7cf8cb271309baedf2'),
 'lab60/art61/ca0fc309f370460e.png': (None, 'ca0fc309f370460e55d9517bf109048430b2f39a0b19a295a92bff1a66fbf15b'),
 'lab60/art61/cb917fb04c986a7d.png': (None, 'cb917fb04c986a7d704ec428b14eb0ded3c447323e4dd3e08d8ee82ac7a512f0'),
 'lab60/art61/cc3d83997a336050.png': (None, 'cc3d83997a33605028da46d1b05362e2112150c9bb8f6e38676f8a5eed3568c2'),
 'lab60/art61/cd47ccafb78f98eb.png': (None, 'cd47ccafb78f98ebc1db89952aad012fcf1d8cdb6903d8b1c577f3adcab8b516'),
 'lab60/art61/cd6c168129b44104.png': (None, 'cd6c168129b44104ca7ef4912ebff70daeb71fe00bb72e93bd27b1d7aca5c55e'),
 'lab60/art61/ceaa75d103d1ed8c.png': (None, 'ceaa75d103d1ed8c9720e7a6e9ff83b7b3d1ffca8c173b0279d3b2240bdbe6b5'),
 'lab60/art61/cf61f193e37bc5d5.png': (None, 'cf61f193e37bc5d5ba4f3ac14f1bbcb9a68b39ebcd9833a03c5dcb8bb387885e'),
 'lab60/art61/d02310b2d496c81f.png': (None, 'd02310b2d496c81f10cdd6efcb2adc8170a4433a02cde3491c5dda8d655b0883'),
 'lab60/art61/d1033827e2b87cbb.png': (None, 'd1033827e2b87cbb0e3ccdfbf418ea2cd23043327fbad5472834f70873a9577d'),
 'lab60/art61/d123b7a9385b2ad6.png': (None, 'd123b7a9385b2ad662cf73c9f0c2214ea6b62b00d588cd011617570fcb5f8881'),
 'lab60/art61/d2c4451ea4dd4371.png': (None, 'd2c4451ea4dd437156c6baf923b1ec93d0656473769c80e139694a5f54de8ea6'),
 'lab60/art61/d3f29412f52c4ac0.png': (None, 'd3f29412f52c4ac0dcffec7c9976e6790f6f0dfc1654bb1d90f90eafacbe2f3a'),
 'lab60/art61/d68e0d75c65b7d7b.png': (None, 'd68e0d75c65b7d7b60e4c715504e9817d6897e2202f887cc76fccae71df79f19'),
 'lab60/art61/d7dd95af1cdf0a82.png': (None, 'd7dd95af1cdf0a82fcbb92c481b9eed40aa0c343b712bbbbef47b047a95d190c'),
 'lab60/art61/d893bc28a162dec4.png': (None, 'd893bc28a162dec46277e337c96cb0aefff1655568184e4afed246186f6b87f0'),
 'lab60/art61/d9541087f84eeeae.png': (None, 'd9541087f84eeeae9816d4f0f4cd45059a7a89ed28dc9107a715df82b3b9cd7d'),
 'lab60/art61/da0dcf3bcba12608.png': (None, 'da0dcf3bcba12608950f32b4cd95913081fd4477d5beee7f8fb3c07b34eea801'),
 'lab60/art61/da264c3d74e20718.png': (None, 'da264c3d74e20718c77bc180894b0b38b574d53099ef86f5fbf8daf91a2c8ae5'),
 'lab60/art61/deff2b0bfd1def35.png': (None, 'deff2b0bfd1def3535d08f23d44fab357232cb1609efbb3e611c624f7cf0cb1d'),
 'lab60/art61/e02bddf223707d19.png': (None, 'e02bddf223707d194ace224fe65444c48c1c2ecaf70b344d8900b682c3b98e78'),
 'lab60/art61/e1dca3a6f8f44e25.png': (None, 'e1dca3a6f8f44e2542ebdfea61d628cce9e4ed3640e23cfaa0370b63b972ff7d'),
 'lab60/art61/e23f54b29d10a929.png': (None, 'e23f54b29d10a9291c7ab374cce6347023951edb49c1fad690d4baedbaa1fd7c'),
 'lab60/art61/e2465e68dc4dcaeb.png': (None, 'e2465e68dc4dcaebd4d45d48eb9d88f021b626663540db44626c6b91bd2f96d0'),
 'lab60/art61/e2d5a5148deb6b6e.png': (None, 'e2d5a5148deb6b6e208594310b0b4200c32d996dc03b00496d9f566518072d08'),
 'lab60/art61/e5459365a37f0f58.png': (None, 'e5459365a37f0f58ecc046702c451dbf2620115882264fb1bc5f7b0b8b0b9f06'),
 'lab60/art61/e70b01a56231dd8f.png': (None, 'e70b01a56231dd8fe74d93300a90c6b224d79886993c5ce8accf45ff743981f0'),
 'lab60/art61/e88f675177057580.png': (None, 'e88f675177057580cf4a08d024719af63e369ae209c38e8d105ffa4ab195b235'),
 'lab60/art61/e8a7e7e359a83e94.png': (None, 'e8a7e7e359a83e9446039bbca543f6adb8bbc0961b6b171fd2fe104ba6fa66f8'),
 'lab60/art61/ea314d9a1beaa4ea.png': (None, 'ea314d9a1beaa4ea441d12adeb4bdffad9e92026a5b32c31727cb9617e63ed7a'),
 'lab60/art61/ec559a6af277d27b.png': (None, 'ec559a6af277d27b159ae6e6b8e855c718d82311bfb020cd0302fe6fe32bca15'),
 'lab60/art61/ed02cbf0b9d27f53.png': (None, 'ed02cbf0b9d27f53a338157c322134ae104770e8080742040161548a3c0c7e27'),
 'lab60/art61/ed8a403ba3204f95.png': (None, 'ed8a403ba3204f95dd36c8fa721750185fc5262551992d60f95fca2d257fbb7a'),
 'lab60/art61/ef73c989abd001ae.png': (None, 'ef73c989abd001ae6e1956884aae47908c6fdcef83b5cb65c5f364ebfeac873b'),
 'lab60/art61/f1d5adae4d19a44e.png': (None, 'f1d5adae4d19a44e70a5c9a9b36e7e490b0d58cb51a00ce658d6e9965ca02f4f'),
 'lab60/art61/f236b045a034df40.png': (None, 'f236b045a034df4085488b33bb4571f413ba2a1cee9bdd41b3373796e0d4c743'),
 'lab60/art61/f23ab5f28f16de9c.png': (None, 'f23ab5f28f16de9c46734ccbaf84b58feffb3de04aa958465e6cf3111557593c'),
 'lab60/art61/f31c6a9af4896aa7.png': (None, 'f31c6a9af4896aa790b4d797b72a3a3bdb48f735aa2fec0e18896d8eeb340d2b'),
 'lab60/art61/f3b4b30851b0fb57.png': (None, 'f3b4b30851b0fb57fb16f13bbd295ef29c402d26f842d411b5c2daa9dc157ff7'),
 'lab60/art61/f48190129e383a44.png': (None, 'f48190129e383a44997874442fecce3d1cabe71698570aab9fad0920bdd23fae'),
 'lab60/art61/f86ff5d418b17e47.png': (None, 'f86ff5d418b17e47ecb70dfac2389ed779b7573cdaba29d627284d16eeebd42b'),
 'lab60/art61/fb6d443201675247.png': (None, 'fb6d443201675247b28d693c216eaa41fed6b5d7870115d0ec95a114861f1856'),
 'lab60/art61/ff23e7cbe4652a16.png': (None, 'ff23e7cbe4652a169fa8236a90ae2a0b422af972c990ba1bc6655b86562934e3'),
 'lab60/art61/ff838e6baaa7093a.png': (None, 'ff838e6baaa7093aec0d064c8f6b75aa2728ab951d01b5118a55c3dc60ef9922'),
 'lab60/art61/tiles.png': (None, '121e66ea51b23b900c91c8ee14b055e5886452a5de98b871d49c8737403dc7ad'),
 'lab60/assemble.mjs': (None, '28a13f6bf174437c1c3004a2960b679f7175083242c869c184d33d79c7b7c8b7'),
 'lab60/catalog.mjs': ('0acbe4a1753c975c61475354f9a322df0ada4a4cd974df3c973408a73d5f0c97', 'dad4e03152d2580a912261edbeb99c52fc945a8644d75b506f21ba5f720d7413'),
 'lab60/electric.mjs': ('010b8b16c94aaac88526407551006f5920e3dd2dfdc39b439443e6c64ca4bd94', 'e731d16ee03ec3b0f24a721c2954209f30f985a143f37a685b6820d41af39d64'),
 'lab60/field.mjs': ('dd99ee80e650b392487566aea3bf09b62a04089a5edd560a65fe5b60e25e60a9', 'cf95e28c19b712f3f503fef12a2eedc39073b48b6080ba74a4163e4b3ab3c41b'),
 'lab60/files.mjs': ('a1aaa550238a0987c6ae5c39ad3872c2e9fc84774c583d7e914024c4bed28779', 'f2e887d3e4d4e4dd73c71a87ff744ef0054e8266d8f07a0e577107bd4bff4169'),
 'lab60/geometry.mjs': (None, 'f9018f37a6ecaf82fc581ef1fde0a6724d94fee9db883560737a74f754ce56c2'),
 'lab60/gesture.mjs': (None, '597388422dad3284a051a8572b9b867d2482b95866a99bbb342fcdd9eb50f6a6'),
 'lab60/lab.css': ('f61e8bcc428e993c065f3c14a9d26fbd633bb087624824d5503d274318ebac46', '58a564e0a3a9035cd9baa3edff3b96d5c4788fd6df11ce3dd39023c580a3fb8f'),
 'lab60/light.mjs': ('91ce6b14c12a8f03d4508bfe3f015a63d8663a23443d870c6ccc85d517e8347f', 'da3b778ab3ca728f06757bc1a3006c67a10ec70c96a47ea879601da13b23bfb8'),
 'lab60/liquid.mjs': ('5f3196a9fbe7f6fdf2f5204bbccf85908539bfb9e95c3f736a3c199b9a81dceb', '89926d4846e3cf76e02f19416b2c363415edf4a039056bc8609635ed724acd5f'),
 'lab60/mechanics.mjs': ('7a97a3117e81b91fce9a17598f127cea141c1539e2b0e44a196ab2fe7f50208d', 'ffc0f89e659205b967fc286e71bb1961a44b2c53c929313c2080419c9d7f5f0e'),
 'lab60/meters.mjs': ('9dca3ff046fa6ead6f4ea0fac595308310975c170d2ccbb962e50932716d5296', '9fe181f71c44cd9ecce0eaec87d1c7697dc3885afafda91f3aae1f1bf7e90f4f'),
 'lab60/records.mjs': ('c09c7c0974db101b5a02243a3d7fc7594d29617bbe13b40fed35fd0237bae9fd', 'd5d0f70be5d9c3fa0380d2b3e70abc64deae8d1dfc89069c327d93d3b28a9997'),
 'lab60/render.mjs': ('8993aa3c72067fddfeed0f8e182d4b881c0463aee0d22a7d09e12acf6e9b94d3', '9cab7188c3616992e2eba0b3453d4ccb18d241cd045da25981460782ad8d60ed'),
 'lab60/scene.mjs': ('9455781f7beb174a02e81f03735f273e52b71cfc87f6d935d28b34ad7a764b5e', '82e79e20f086e4392511457d463c5bdf5586254a10bf9773d2378afa02cbdd26'),
 'lab60/sprites.mjs': (None, '1f3a7c49754d3395e6d6da4d50963c92e3a343d4d709aae135df8e261a0e8c1f'),
 'sw.js': ('34a783ca8601b881f3b7ef356de53dccfa83f7b9f32a57f939dffaadc47c2341', '58132b0d71f88a4c2d17ea4a93b11ccfaf99370d31f9d4475720c25ee4508753'),
 'tests/lab61.mjs': (None, 'f13e24fbad0ca46b344eead130b6eb24e1c4c6bac0fdfa300d40857cc1e694cb'),
 'tests/legacy61.physlab': (None, '91c98c70cb8f584b1a64a92dcd896e585407e54efdeb6526bb3314b482d58f09'),
 'tests/test_lab60.py': ('1efcce15ce317cfc3c60de0d1bfbc2449f9d782824528b2625621dcb7b752188', '07a2b77846698351c030a406c6ec0213477a92f7dab7311dca7a3f36993c23ca')}

def check(ok, reason):
    if not ok:
        raise SystemExit(reason)

def digest(data):
    return hashlib.sha256(data).hexdigest()

def normalize(name, data):
    return data if name.endswith('.png') else data.replace(b'\r\n', b'\n')

def verified(data):
    for head in re.findall(rb'<head\b[^>]*>(.*?)</head>', data, re.S|re.I):
        for tag in re.findall(rb'<meta\b[^>]*>', head, re.I):
            # Match plain or backslash-escaped HTML attributes in Python source.
            tag = tag.replace(b'\\"', b'"').replace(b"\\'", b"'")
            if re.search(rb"""\bname\s*=\s*["']google-site-verification["']""", tag, re.I) and re.search(rb"""\bcontent\s*=\s*["'][a-zA-Z0-9_-]{10,}["']""",tag,re.I):
                return True
    return False

def write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent,delete=False) as out:
        out.write(data)
        tmp=Path(out.name)
    try:
        tmp.chmod(path.stat().st_mode & 0o777 if path.exists() else 0o644)
        os.replace(tmp,path)
    finally:
        tmp.unlink(missing_ok=True)

def upgrade(root, apply, clean):
    root=root.resolve()
    check(HERE!=root and root not in HERE.parents,'Giải nén bộ cập nhật riêng, bên ngoài kho Git.')
    protect=root/'drawings.py'
    check(protect.is_file() and not protect.is_symlink(),'Thiếu drawings.py hoặc đường dẫn không an toàn.')
    saved=protect.read_bytes()
    if clean:
        check(not (root/'.git').exists() and digest(saved)==OLD_DRAW,'--clean-zip chỉ dành cho bản ZIP sạch ở thư mục thử.')
    else:
        check(verified(saved),'Dừng trước khi ghi. Không tìm thấy thẻ xác minh thật trong head của drawings.py. Hãy kiểm tra nhánh đã triển khai.')
    pending=[]
    for name,(before,after) in FILES.items():
        path=root/name
        check(path.resolve()==path and not path.is_symlink() and path!=protect,'Đường dẫn không hợp lệ '+name)
        src=HERE/name
        check(src.is_file() and not src.is_symlink(),'Thiếu '+name)
        data=normalize(name,src.read_bytes())
        check(digest(data)==after,'Nội dung gói khác bản đã kiểm tra '+name)
        if name.endswith('.py'):
            ast.parse(data)
        old=path.read_bytes() if path.exists() else None
        if old is not None and normalize(name,old)==data:
            continue
        if before is None:
            check(old is None,'Tệp riêng đã tồn tại '+name)
        elif old is None:
            check(name=='PROGRESS.md','Không thấy tệp nền '+name)
        elif digest(normalize(name,old))!=before:
            if name=='PROGRESS.md':
                if normalize(name,old).endswith(data):
                    continue
                data=normalize(name,old)+b'\n\n'+data
            else:
                check(False,'Dừng trước khi ghi. Mã hiện hành có thay đổi riêng ở '+name+'. Đối chiếu diff với v6.0.')
        if old and not name.endswith('.png') and b'\r\n' in old:
            data=data.replace(b'\n',b'\r\n')
        pending.append((path,old,data))
    installer = root / 'apply_lab61.py'
    check(not installer.is_symlink(),'Đường dẫn không hợp lệ')
    if installer.exists():
        check(installer.read_bytes()==Path(__file__).read_bytes(),'Có sẵn trình cập nhật khác.')
    else:
        pending.append((installer,None,Path(__file__).read_bytes()))
    print('Đã kiểm tra. Số tệp cần cập nhật',len(pending))
    if not apply:
        return
    done=[]
    try:
        for path,old,data in pending:
            check((path.read_bytes() if path.exists() else None)==old,'Tệp vừa thay đổi. Dừng để tránh ghi đè.')
            write(path,data)
            done.append((path,old))
            check(path.read_bytes()==data,'Sai nội dung sau ghi')
        check(protect.read_bytes()==saved,'drawings.py bị thay đổi bên ngoài trong lúc ghép.')
    except BaseException:
        for path,old in reversed(done):
            if old is None:
                path.unlink(missing_ok=True)
            else:
                write(path,old)
        raise
    print('Đã ghép cục bộ và đối chiếu nguyên văn drawings.py. Chưa đẩy GitHub.')

if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('repository',type=Path)
    cli.add_argument('--apply',action='store_true')
    cli.add_argument('--clean-zip',action='store_true',help='Kiểm thử ZIP 6.0 gốc, không dùng cho Git hoặc production.')
    a=cli.parse_args()
    upgrade(a.repository,a.apply,a.clean_zip)
