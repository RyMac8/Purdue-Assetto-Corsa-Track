"""Buildings the map lacks, outlines traced from the CC0 2023 Indiana aerial photo (east, north in metres). Heights come from the laser scan unless a store entry sets one."""
EXTRA={
9000001:(dict(building='retail',name='Goodrich Quality Theater',amenity='cinema'),[(169,-621),(181,-625),(199,-629),(212,-634),(221,-638),(222,-643),(215,-671),(195,-670.5),(176,-665.5),(157,-658.5),(166,-628)]),
9000002:(dict(building='retail',name='Wabash Landing shops, west'),[(145,-662),(160,-665.5),(161,-660.5),(176,-667),(195,-672),(214,-672),(205,-706),(172,-684.5),(162,-683),(142,-674)]),
9000003:(dict(building='retail',name='Wabash Landing shops, middle'),[(222,-647),(239,-651.5),(250,-667),(263,-692),(257,-712),(217,-711),(206,-708),(213,-676)]),
9000004:(dict(building='retail',name='Wabash Landing shops, east'),[(219,-712.2),(256,-712.2),(258,-727),(265,-739),(265,-754),(245,-760)]),
9000006:(dict(building='retail'),[(31,-617),(41,-619),(36,-641),(26,-638)]),
9000007:(dict(building='apartments'),[(-410,-338),(-390,-338),(-390,-382),(-410,-382)]),
9000009:(dict(building='apartments'),[(326,259),(342,259),(342,275),(326,275)]),
9000010:(dict(building='apartments',name='Rambler'),[(-34,-594),(41,-590),(41,-548),(-20,-548)]),      # seven floors, new since the photo: placed by eye
9000011:(dict(building='yes'),[(72,-501),(93,-501),(93,-513),(72,-513)]),
}
GONE=set()
