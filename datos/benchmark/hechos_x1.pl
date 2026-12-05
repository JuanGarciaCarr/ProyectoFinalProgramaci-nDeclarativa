% Archivo generado por python/preparar_datos.py. No editar a mano.
% Fuente: PD4_Dataset_Ventas_y_Referencia.xlsx (datos reales del SRI,
% Ventas_Compras 2026, Portal de Datos Abiertos del Ecuador).

:- encoding(utf8).
% Los hechos son dinámicos para poder aprender (assertz/retract).
% 'incremental' avisa al tabling cuando estos hechos cambian.
:- dynamic pais/1 as incremental.
:- dynamic provincia_en/2 as incremental.
:- dynamic canton_en/2 as incremental.
:- dynamic sector/1 as incremental.
:- dynamic venta/8 as incremental.

% pais(Pais).
pais('Ecuador').

% provincia_en(Provincia, Pais).
provincia_en('Azuay', 'Ecuador').
provincia_en('Loja', 'Ecuador').
provincia_en('Pichincha', 'Ecuador').

% canton_en(Canton, Provincia)  (hoja Catalogo_Geografico).
canton_en('Cuenca', 'Azuay').
canton_en('Gualaceo', 'Azuay').
canton_en('Paute', 'Azuay').
canton_en('Loja', 'Loja').
canton_en('Catamayo', 'Loja').
canton_en('Quito', 'Pichincha').
canton_en('Cayambe', 'Pichincha').

% sector(Sector)  (sector económico CIIU, nivel 1).
sector('Agricultura').
sector('Alojamiento').
sector('Comercio').
sector('Construccion').
sector('Manufactura').

% venta(Id, fecha(Anio,Mes), Canton, Provincia, Sector, VentasLocales, Exportaciones, Total).
% Cada hecho es el total mensual (USD) de un sector en un cantón.
venta(1, fecha(2026,1), 'Cuenca', 'Azuay', 'Agricultura', 3520290.51, 2020034.61, 5540325.12).
venta(2, fecha(2026,1), 'Cuenca', 'Azuay', 'Manufactura', 144005341.56, 8654591.35, 152659932.91).
venta(3, fecha(2026,1), 'Cuenca', 'Azuay', 'Construccion', 12965290.42, 0.0, 12965290.42).
venta(4, fecha(2026,1), 'Cuenca', 'Azuay', 'Comercio', 372413725.19, 587312.66, 373001037.85).
venta(5, fecha(2026,1), 'Cuenca', 'Azuay', 'Alojamiento', 14989227.75, 852.0, 14990079.75).
venta(6, fecha(2026,1), 'Gualaceo', 'Azuay', 'Agricultura', 296941.34, 574260.16, 871201.5).
venta(7, fecha(2026,1), 'Gualaceo', 'Azuay', 'Manufactura', 529532.01, 0.0, 529532.01).
venta(8, fecha(2026,1), 'Gualaceo', 'Azuay', 'Construccion', 149375.88, 0.0, 149375.88).
venta(9, fecha(2026,1), 'Gualaceo', 'Azuay', 'Comercio', 5292192.11, 5500.0, 5297692.11).
venta(10, fecha(2026,1), 'Gualaceo', 'Azuay', 'Alojamiento', 233984.64, 0.0, 233984.64).
venta(11, fecha(2026,1), 'Paute', 'Azuay', 'Agricultura', 257168.92, 28794.88, 285963.8).
venta(12, fecha(2026,1), 'Paute', 'Azuay', 'Manufactura', 117572.69, 0.0, 117572.69).
venta(13, fecha(2026,1), 'Paute', 'Azuay', 'Construccion', 293733.94, 0.0, 293733.94).
venta(14, fecha(2026,1), 'Paute', 'Azuay', 'Comercio', 4050900.69, 0.0, 4050900.69).
venta(15, fecha(2026,1), 'Paute', 'Azuay', 'Alojamiento', 117338.71, 0.0, 117338.71).
venta(16, fecha(2026,1), 'Loja', 'Loja', 'Agricultura', 1342039.04, 10050.0, 1352089.04).
venta(17, fecha(2026,1), 'Loja', 'Loja', 'Manufactura', 6784603.08, 176830.19, 6961433.27).
venta(18, fecha(2026,1), 'Loja', 'Loja', 'Construccion', 2885276.94, 0.0, 2885276.94).
venta(19, fecha(2026,1), 'Loja', 'Loja', 'Comercio', 71523827.28, 9131.04, 71532958.32).
venta(20, fecha(2026,1), 'Loja', 'Loja', 'Alojamiento', 2161251.65, 0.0, 2161251.65).
venta(21, fecha(2026,1), 'Catamayo', 'Loja', 'Agricultura', 1354682.62, 0.0, 1354682.62).
venta(22, fecha(2026,1), 'Catamayo', 'Loja', 'Manufactura', 1453545.94, 22836.64, 1476382.58).
venta(23, fecha(2026,1), 'Catamayo', 'Loja', 'Construccion', 598813.25, 0.0, 598813.25).
venta(24, fecha(2026,1), 'Catamayo', 'Loja', 'Comercio', 4319871.45, 428450.0, 4748321.45).
venta(25, fecha(2026,1), 'Catamayo', 'Loja', 'Alojamiento', 233219.14, 0.0, 233219.14).
venta(26, fecha(2026,1), 'Quito', 'Pichincha', 'Agricultura', 61610291.5, 70623892.56, 132234184.06).
venta(27, fecha(2026,1), 'Quito', 'Pichincha', 'Manufactura', 780911857.08, 77985437.56, 858897294.64).
venta(28, fecha(2026,1), 'Quito', 'Pichincha', 'Construccion', 111645475.64, 261736.23, 111907211.87).
venta(29, fecha(2026,1), 'Quito', 'Pichincha', 'Comercio', 2961298509.49, 527065354.8, 3488363864.29).
venta(30, fecha(2026,1), 'Quito', 'Pichincha', 'Alojamiento', 125745732.41, 389992.25, 126135724.66).
venta(31, fecha(2026,1), 'Cayambe', 'Pichincha', 'Agricultura', 14429239.54, 41969123.01, 56398362.55).
venta(32, fecha(2026,1), 'Cayambe', 'Pichincha', 'Manufactura', 4203530.87, 0.0, 4203530.87).
venta(33, fecha(2026,1), 'Cayambe', 'Pichincha', 'Construccion', 975220.54, 6450.5, 981671.04).
venta(34, fecha(2026,1), 'Cayambe', 'Pichincha', 'Comercio', 18802647.56, 4750624.33, 23553271.89).
venta(35, fecha(2026,1), 'Cayambe', 'Pichincha', 'Alojamiento', 1348312.73, 0.0, 1348312.73).
venta(36, fecha(2026,2), 'Cuenca', 'Azuay', 'Agricultura', 3237085.42, 1987309.2, 5224394.62).
venta(37, fecha(2026,2), 'Cuenca', 'Azuay', 'Manufactura', 139474692.76, 8181353.91, 147656046.67).
venta(38, fecha(2026,2), 'Cuenca', 'Azuay', 'Construccion', 15106356.31, 2000.0, 15108356.31).
venta(39, fecha(2026,2), 'Cuenca', 'Azuay', 'Comercio', 339841302.57, 552607.26, 340393909.83).
venta(40, fecha(2026,2), 'Cuenca', 'Azuay', 'Alojamiento', 14344743.83, 0.0, 14344743.83).
venta(41, fecha(2026,2), 'Gualaceo', 'Azuay', 'Agricultura', 268970.32, 571681.76, 840652.08).
venta(42, fecha(2026,2), 'Gualaceo', 'Azuay', 'Manufactura', 539355.04, 0.0, 539355.04).
venta(43, fecha(2026,2), 'Gualaceo', 'Azuay', 'Construccion', 405064.79, 0.0, 405064.79).
venta(44, fecha(2026,2), 'Gualaceo', 'Azuay', 'Comercio', 4896087.21, 5500.0, 4901587.21).
venta(45, fecha(2026,2), 'Gualaceo', 'Azuay', 'Alojamiento', 223340.45, 0.0, 223340.45).
venta(46, fecha(2026,2), 'Paute', 'Azuay', 'Agricultura', 141248.68, 32917.71, 174166.39).
venta(47, fecha(2026,2), 'Paute', 'Azuay', 'Manufactura', 286901.28, 0.0, 286901.28).
venta(48, fecha(2026,2), 'Paute', 'Azuay', 'Construccion', 195116.81, 0.0, 195116.81).
venta(49, fecha(2026,2), 'Paute', 'Azuay', 'Comercio', 3929631.18, 0.0, 3929631.18).
venta(50, fecha(2026,2), 'Paute', 'Azuay', 'Alojamiento', 148123.41, 0.0, 148123.41).
venta(51, fecha(2026,2), 'Loja', 'Loja', 'Agricultura', 1326429.35, 0.0, 1326429.35).
venta(52, fecha(2026,2), 'Loja', 'Loja', 'Manufactura', 6466847.58, 148333.94, 6615181.52).
venta(53, fecha(2026,2), 'Loja', 'Loja', 'Construccion', 2857772.67, 0.0, 2857772.67).
venta(54, fecha(2026,2), 'Loja', 'Loja', 'Comercio', 65430700.34, 10898.52, 65441598.86).
venta(55, fecha(2026,2), 'Loja', 'Loja', 'Alojamiento', 2082710.52, 0.0, 2082710.52).
venta(56, fecha(2026,2), 'Catamayo', 'Loja', 'Agricultura', 1000548.41, 0.0, 1000548.41).
venta(57, fecha(2026,2), 'Catamayo', 'Loja', 'Manufactura', 1587608.8, 14404.25, 1602013.05).
venta(58, fecha(2026,2), 'Catamayo', 'Loja', 'Construccion', 111254.5, 0.0, 111254.5).
venta(59, fecha(2026,2), 'Catamayo', 'Loja', 'Comercio', 3996226.27, 387068.0, 4383294.27).
venta(60, fecha(2026,2), 'Catamayo', 'Loja', 'Alojamiento', 246728.03, 0.0, 246728.03).
venta(61, fecha(2026,2), 'Quito', 'Pichincha', 'Agricultura', 57841237.09, 58223856.0, 116065093.09).
venta(62, fecha(2026,2), 'Quito', 'Pichincha', 'Manufactura', 755997675.34, 68518144.1, 824515819.44).
venta(63, fecha(2026,2), 'Quito', 'Pichincha', 'Construccion', 136384991.26, 193777.56, 136578768.82).
venta(64, fecha(2026,2), 'Quito', 'Pichincha', 'Comercio', 2819292048.09, 548348154.29, 3367640202.38).
venta(65, fecha(2026,2), 'Quito', 'Pichincha', 'Alojamiento', 127196382.39, 426050.08, 127622432.47).
venta(66, fecha(2026,2), 'Cayambe', 'Pichincha', 'Agricultura', 12340605.22, 36506960.04, 48847565.26).
venta(67, fecha(2026,2), 'Cayambe', 'Pichincha', 'Manufactura', 3707068.86, 0.0, 3707068.86).
venta(68, fecha(2026,2), 'Cayambe', 'Pichincha', 'Construccion', 957911.69, 14104.0, 972015.69).
venta(69, fecha(2026,2), 'Cayambe', 'Pichincha', 'Comercio', 17936243.57, 5741166.6, 23677410.17).
venta(70, fecha(2026,2), 'Cayambe', 'Pichincha', 'Alojamiento', 1426281.53, 0.0, 1426281.53).
venta(71, fecha(2026,3), 'Cuenca', 'Azuay', 'Agricultura', 3749343.57, 1227803.45, 4977147.02).
venta(72, fecha(2026,3), 'Cuenca', 'Azuay', 'Manufactura', 181190653.3, 11079701.46, 192270354.76).
venta(73, fecha(2026,3), 'Cuenca', 'Azuay', 'Construccion', 24795894.86, 1150.32, 24797045.18).
venta(74, fecha(2026,3), 'Cuenca', 'Azuay', 'Comercio', 423074462.93, 755028.75, 423829491.68).
venta(75, fecha(2026,3), 'Cuenca', 'Azuay', 'Alojamiento', 15028437.68, 2000.0, 15030437.68).
venta(76, fecha(2026,3), 'Gualaceo', 'Azuay', 'Agricultura', 208733.66, 794931.93, 1003665.59).
venta(77, fecha(2026,3), 'Gualaceo', 'Azuay', 'Manufactura', 676545.82, 0.0, 676545.82).
venta(78, fecha(2026,3), 'Gualaceo', 'Azuay', 'Construccion', 336530.18, 0.0, 336530.18).
venta(79, fecha(2026,3), 'Gualaceo', 'Azuay', 'Comercio', 5497649.52, 100.0, 5497749.52).
venta(80, fecha(2026,3), 'Gualaceo', 'Azuay', 'Alojamiento', 215501.87, 0.0, 215501.87).
venta(81, fecha(2026,3), 'Paute', 'Azuay', 'Agricultura', 189349.62, 784.0, 190133.62).
venta(82, fecha(2026,3), 'Paute', 'Azuay', 'Manufactura', 175714.14, 0.0, 175714.14).
venta(83, fecha(2026,3), 'Paute', 'Azuay', 'Construccion', 489670.94, 0.0, 489670.94).
venta(84, fecha(2026,3), 'Paute', 'Azuay', 'Comercio', 4270973.51, 0.0, 4270973.51).
venta(85, fecha(2026,3), 'Paute', 'Azuay', 'Alojamiento', 136194.08, 0.0, 136194.08).
venta(86, fecha(2026,3), 'Loja', 'Loja', 'Agricultura', 1395451.47, 0.0, 1395451.47).
venta(87, fecha(2026,3), 'Loja', 'Loja', 'Manufactura', 8044297.79, 330334.9, 8374632.69).
venta(88, fecha(2026,3), 'Loja', 'Loja', 'Construccion', 5406146.9, 0.0, 5406146.9).
venta(89, fecha(2026,3), 'Loja', 'Loja', 'Comercio', 76174544.19, 9551.28, 76184095.47).
venta(90, fecha(2026,3), 'Loja', 'Loja', 'Alojamiento', 2264196.14, 0.0, 2264196.14).
venta(91, fecha(2026,3), 'Catamayo', 'Loja', 'Agricultura', 144052.34, 0.0, 144052.34).
venta(92, fecha(2026,3), 'Catamayo', 'Loja', 'Manufactura', 2024740.02, 0.0, 2024740.02).
venta(93, fecha(2026,3), 'Catamayo', 'Loja', 'Construccion', 251173.43, 0.0, 251173.43).
venta(94, fecha(2026,3), 'Catamayo', 'Loja', 'Comercio', 4645450.32, 193534.0, 4838984.32).
venta(95, fecha(2026,3), 'Catamayo', 'Loja', 'Alojamiento', 192745.39, 0.0, 192745.39).
venta(96, fecha(2026,3), 'Quito', 'Pichincha', 'Agricultura', 64420662.24, 54023972.89, 118444635.13).
venta(97, fecha(2026,3), 'Quito', 'Pichincha', 'Manufactura', 890742862.93, 77209078.25, 967951941.18).
venta(98, fecha(2026,3), 'Quito', 'Pichincha', 'Construccion', 167387522.11, 670665.32, 168058187.43).
venta(99, fecha(2026,3), 'Quito', 'Pichincha', 'Comercio', 3295792297.24, 604437299.99, 3900229597.23).
venta(100, fecha(2026,3), 'Quito', 'Pichincha', 'Alojamiento', 142772743.99, 190318.66, 142963062.65).
venta(101, fecha(2026,3), 'Cayambe', 'Pichincha', 'Agricultura', 13052770.96, 28235057.43, 41287828.39).
venta(102, fecha(2026,3), 'Cayambe', 'Pichincha', 'Manufactura', 4554956.07, 0.0, 4554956.07).
venta(103, fecha(2026,3), 'Cayambe', 'Pichincha', 'Construccion', 1390108.87, 2315.5, 1392424.37).
venta(104, fecha(2026,3), 'Cayambe', 'Pichincha', 'Comercio', 20108037.3, 3199905.16, 23307942.46).
venta(105, fecha(2026,3), 'Cayambe', 'Pichincha', 'Alojamiento', 1496341.92, 0.0, 1496341.92).
venta(106, fecha(2026,4), 'Cuenca', 'Azuay', 'Agricultura', 3235454.29, 1882143.45, 5117597.74).
venta(107, fecha(2026,4), 'Cuenca', 'Azuay', 'Manufactura', 183991825.39, 11239926.76, 195231752.15).
venta(108, fecha(2026,4), 'Cuenca', 'Azuay', 'Construccion', 19453486.67, 5395.91, 19458882.58).
venta(109, fecha(2026,4), 'Cuenca', 'Azuay', 'Comercio', 440806853.47, 339159.24, 441146012.71).
venta(110, fecha(2026,4), 'Cuenca', 'Azuay', 'Alojamiento', 15405058.52, 0.01, 15405058.53).
venta(111, fecha(2026,4), 'Gualaceo', 'Azuay', 'Agricultura', 316502.92, 778686.04, 1095188.96).
venta(112, fecha(2026,4), 'Gualaceo', 'Azuay', 'Manufactura', 631709.81, 0.0, 631709.81).
venta(113, fecha(2026,4), 'Gualaceo', 'Azuay', 'Construccion', 136647.7, 0.0, 136647.7).
venta(114, fecha(2026,4), 'Gualaceo', 'Azuay', 'Comercio', 5654870.52, 0.0, 5654870.52).
venta(115, fecha(2026,4), 'Gualaceo', 'Azuay', 'Alojamiento', 199492.28, 0.0, 199492.28).
venta(116, fecha(2026,4), 'Paute', 'Azuay', 'Agricultura', 127363.12, 2636.5, 129999.62).
venta(117, fecha(2026,4), 'Paute', 'Azuay', 'Manufactura', 146214.04, 0.0, 146214.04).
venta(118, fecha(2026,4), 'Paute', 'Azuay', 'Construccion', 189972.71, 0.0, 189972.71).
venta(119, fecha(2026,4), 'Paute', 'Azuay', 'Comercio', 4330167.31, 0.0, 4330167.31).
venta(120, fecha(2026,4), 'Paute', 'Azuay', 'Alojamiento', 132780.37, 0.0, 132780.37).
venta(121, fecha(2026,4), 'Loja', 'Loja', 'Agricultura', 1411386.66, 73500.0, 1484886.66).
venta(122, fecha(2026,4), 'Loja', 'Loja', 'Manufactura', 7830904.6, 275705.75, 8106610.35).
venta(123, fecha(2026,4), 'Loja', 'Loja', 'Construccion', 6642551.18, 0.0, 6642551.18).
venta(124, fecha(2026,4), 'Loja', 'Loja', 'Comercio', 77927459.88, 9846.7, 77937306.58).
venta(125, fecha(2026,4), 'Loja', 'Loja', 'Alojamiento', 2237478.37, 0.0, 2237478.37).
venta(126, fecha(2026,4), 'Catamayo', 'Loja', 'Agricultura', 368094.87, 0.0, 368094.87).
venta(127, fecha(2026,4), 'Catamayo', 'Loja', 'Manufactura', 1610423.35, 7077.33, 1617500.68).
venta(128, fecha(2026,4), 'Catamayo', 'Loja', 'Construccion', 166325.77, 0.0, 166325.77).
venta(129, fecha(2026,4), 'Catamayo', 'Loja', 'Comercio', 4428592.45, 0.0, 4428592.45).
venta(130, fecha(2026,4), 'Catamayo', 'Loja', 'Alojamiento', 210798.01, 0.0, 210798.01).
venta(131, fecha(2026,4), 'Quito', 'Pichincha', 'Agricultura', 70260076.9, 72581189.04, 142841265.94).
venta(132, fecha(2026,4), 'Quito', 'Pichincha', 'Manufactura', 855933192.9, 92509402.08, 948442594.98).
venta(133, fecha(2026,4), 'Quito', 'Pichincha', 'Construccion', 153109411.85, 1052283.75, 154161695.6).
venta(134, fecha(2026,4), 'Quito', 'Pichincha', 'Comercio', 3394555116.41, 836573827.83, 4231128944.24).
venta(135, fecha(2026,4), 'Quito', 'Pichincha', 'Alojamiento', 142285685.45, 369664.96, 142655350.41).
venta(136, fecha(2026,4), 'Cayambe', 'Pichincha', 'Agricultura', 13002797.53, 38388825.8, 51391623.33).
venta(137, fecha(2026,4), 'Cayambe', 'Pichincha', 'Manufactura', 4492577.35, 3076.0, 4495653.35).
venta(138, fecha(2026,4), 'Cayambe', 'Pichincha', 'Construccion', 1415380.34, 6717.0, 1422097.34).
venta(139, fecha(2026,4), 'Cayambe', 'Pichincha', 'Comercio', 19793173.73, 3338722.84, 23131896.57).
venta(140, fecha(2026,4), 'Cayambe', 'Pichincha', 'Alojamiento', 1539548.05, 0.0, 1539548.05).
venta(141, fecha(2026,5), 'Cuenca', 'Azuay', 'Agricultura', 3445837.64, 1932348.68, 5378186.32).
venta(142, fecha(2026,5), 'Cuenca', 'Azuay', 'Manufactura', 183919147.06, 9980487.5, 193899634.56).
venta(143, fecha(2026,5), 'Cuenca', 'Azuay', 'Construccion', 21935693.12, 0.0, 21935693.12).
venta(144, fecha(2026,5), 'Cuenca', 'Azuay', 'Comercio', 424117075.17, 911635.08, 425028710.25).
venta(145, fecha(2026,5), 'Cuenca', 'Azuay', 'Alojamiento', 16593359.25, 375.71, 16593734.96).
venta(146, fecha(2026,5), 'Gualaceo', 'Azuay', 'Agricultura', 444923.94, 774679.31, 1219603.25).
venta(147, fecha(2026,5), 'Gualaceo', 'Azuay', 'Manufactura', 667043.22, 0.0, 667043.22).
venta(148, fecha(2026,5), 'Gualaceo', 'Azuay', 'Construccion', 217284.71, 0.0, 217284.71).
venta(149, fecha(2026,5), 'Gualaceo', 'Azuay', 'Comercio', 5513991.91, 1500.0, 5515491.91).
venta(150, fecha(2026,5), 'Gualaceo', 'Azuay', 'Alojamiento', 230788.38, 0.0, 230788.38).
venta(151, fecha(2026,5), 'Paute', 'Azuay', 'Agricultura', 144808.92, 8222.19, 153031.11).
venta(152, fecha(2026,5), 'Paute', 'Azuay', 'Manufactura', 133462.03, 0.0, 133462.03).
venta(153, fecha(2026,5), 'Paute', 'Azuay', 'Construccion', 289720.34, 0.0, 289720.34).
venta(154, fecha(2026,5), 'Paute', 'Azuay', 'Comercio', 4474834.64, 0.0, 4474834.64).
venta(155, fecha(2026,5), 'Paute', 'Azuay', 'Alojamiento', 124030.68, 0.0, 124030.68).
venta(156, fecha(2026,5), 'Loja', 'Loja', 'Agricultura', 1215539.36, 0.0, 1215539.36).
venta(157, fecha(2026,5), 'Loja', 'Loja', 'Manufactura', 7591626.33, 231541.58, 7823167.91).
venta(158, fecha(2026,5), 'Loja', 'Loja', 'Construccion', 4671676.49, 0.0, 4671676.49).
venta(159, fecha(2026,5), 'Loja', 'Loja', 'Comercio', 76923425.06, 8341.14, 76931766.2).
venta(160, fecha(2026,5), 'Loja', 'Loja', 'Alojamiento', 2423387.94, 0.0, 2423387.94).
venta(161, fecha(2026,5), 'Catamayo', 'Loja', 'Agricultura', 825423.89, 0.0, 825423.89).
venta(162, fecha(2026,5), 'Catamayo', 'Loja', 'Manufactura', 1525342.23, 0.0, 1525342.23).
venta(163, fecha(2026,5), 'Catamayo', 'Loja', 'Construccion', 172357.84, 0.0, 172357.84).
venta(164, fecha(2026,5), 'Catamayo', 'Loja', 'Comercio', 4422924.05, 203984.0, 4626908.05).
venta(165, fecha(2026,5), 'Catamayo', 'Loja', 'Alojamiento', 199237.04, 0.0, 199237.04).
venta(166, fecha(2026,5), 'Quito', 'Pichincha', 'Agricultura', 67137953.05, 60455091.64, 127593044.69).
venta(167, fecha(2026,5), 'Quito', 'Pichincha', 'Manufactura', 836061977.83, 74618646.17, 910680624.0).
venta(168, fecha(2026,5), 'Quito', 'Pichincha', 'Construccion', 168923223.62, 1148661.48, 170071885.1).
venta(169, fecha(2026,5), 'Quito', 'Pichincha', 'Comercio', 3461864633.98, 741571094.53, 4203435728.51).
venta(170, fecha(2026,5), 'Quito', 'Pichincha', 'Alojamiento', 141474238.26, 302733.87, 141776972.13).
venta(171, fecha(2026,5), 'Cayambe', 'Pichincha', 'Agricultura', 11565732.98, 30939894.9, 42505627.88).
venta(172, fecha(2026,5), 'Cayambe', 'Pichincha', 'Manufactura', 4106273.79, 11211.04, 4117484.83).
venta(173, fecha(2026,5), 'Cayambe', 'Pichincha', 'Construccion', 1298597.9, 8495.0, 1307092.9).
venta(174, fecha(2026,5), 'Cayambe', 'Pichincha', 'Comercio', 19612394.12, 3122660.41, 22735054.53).
venta(175, fecha(2026,5), 'Cayambe', 'Pichincha', 'Alojamiento', 1403580.92, 418.39, 1403999.31).
venta(176, fecha(2026,6), 'Cuenca', 'Azuay', 'Agricultura', 13509646.46, 1182028.88, 14691675.34).
venta(177, fecha(2026,6), 'Cuenca', 'Azuay', 'Manufactura', 187123458.85, 10849506.49, 197972965.34).
venta(178, fecha(2026,6), 'Cuenca', 'Azuay', 'Construccion', 25753812.09, 2200.0, 25756012.09).
venta(179, fecha(2026,6), 'Cuenca', 'Azuay', 'Comercio', 415410801.27, 1168253.05, 416579054.32).
venta(180, fecha(2026,6), 'Cuenca', 'Azuay', 'Alojamiento', 20860299.09, 4004.61, 20864303.7).
venta(181, fecha(2026,6), 'Gualaceo', 'Azuay', 'Agricultura', 919246.19, 446538.03, 1365784.22).
venta(182, fecha(2026,6), 'Gualaceo', 'Azuay', 'Manufactura', 1648835.98, 0.0, 1648835.98).
venta(183, fecha(2026,6), 'Gualaceo', 'Azuay', 'Construccion', 442995.8, 0.0, 442995.8).
venta(184, fecha(2026,6), 'Gualaceo', 'Azuay', 'Comercio', 5710193.95, 0.0, 5710193.95).
venta(185, fecha(2026,6), 'Gualaceo', 'Azuay', 'Alojamiento', 274352.87, 0.0, 274352.87).
venta(186, fecha(2026,6), 'Paute', 'Azuay', 'Agricultura', 879919.78, 20689.42, 900609.2).
venta(187, fecha(2026,6), 'Paute', 'Azuay', 'Manufactura', 358981.39, 0.0, 358981.39).
venta(188, fecha(2026,6), 'Paute', 'Azuay', 'Construccion', 344212.85, 0.0, 344212.85).
venta(189, fecha(2026,6), 'Paute', 'Azuay', 'Comercio', 4708411.21, 0.0, 4708411.21).
venta(190, fecha(2026,6), 'Paute', 'Azuay', 'Alojamiento', 150162.82, 0.0, 150162.82).
venta(191, fecha(2026,6), 'Loja', 'Loja', 'Agricultura', 3634648.94, 0.0, 3634648.94).
venta(192, fecha(2026,6), 'Loja', 'Loja', 'Manufactura', 16380859.07, 313705.57, 16694564.64).
venta(193, fecha(2026,6), 'Loja', 'Loja', 'Construccion', 5437079.13, 0.0, 5437079.13).
venta(194, fecha(2026,6), 'Loja', 'Loja', 'Comercio', 78746529.63, 6093.68, 78752623.31).
venta(195, fecha(2026,6), 'Loja', 'Loja', 'Alojamiento', 8122579.55, 0.0, 8122579.55).
venta(196, fecha(2026,6), 'Catamayo', 'Loja', 'Agricultura', 1331262.53, 0.0, 1331262.53).
venta(197, fecha(2026,6), 'Catamayo', 'Loja', 'Manufactura', 2982092.6, 0.0, 2982092.6).
venta(198, fecha(2026,6), 'Catamayo', 'Loja', 'Construccion', 78815.79, 0.0, 78815.79).
venta(199, fecha(2026,6), 'Catamayo', 'Loja', 'Comercio', 6368640.13, 0.0, 6368640.13).
venta(200, fecha(2026,6), 'Catamayo', 'Loja', 'Alojamiento', 412018.65, 0.0, 412018.65).
venta(201, fecha(2026,6), 'Quito', 'Pichincha', 'Agricultura', 107068816.61, 53376785.64, 160445602.25).
venta(202, fecha(2026,6), 'Quito', 'Pichincha', 'Manufactura', 881987393.62, 83619867.02, 965607260.64).
venta(203, fecha(2026,6), 'Quito', 'Pichincha', 'Construccion', 169931242.4, 674493.94, 170605736.34).
venta(204, fecha(2026,6), 'Quito', 'Pichincha', 'Comercio', 3599949662.21, 1011390400.93, 4611340063.14).
venta(205, fecha(2026,6), 'Quito', 'Pichincha', 'Alojamiento', 152930964.38, 303084.19, 153234048.57).
venta(206, fecha(2026,6), 'Cayambe', 'Pichincha', 'Agricultura', 32009421.79, 28402594.35, 60412016.14).
venta(207, fecha(2026,6), 'Cayambe', 'Pichincha', 'Manufactura', 6533000.31, 0.0, 6533000.31).
venta(208, fecha(2026,6), 'Cayambe', 'Pichincha', 'Construccion', 2300084.1, 6598.51, 2306682.61).
venta(209, fecha(2026,6), 'Cayambe', 'Pichincha', 'Comercio', 25780173.2, 3637445.28, 29417618.48).
venta(210, fecha(2026,6), 'Cayambe', 'Pichincha', 'Alojamiento', 3287446.17, 5573.0, 3293019.17).
