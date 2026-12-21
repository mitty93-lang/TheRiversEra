// MB-01/O-01 Rev A. Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC.
// Dimensions in mm. Station base and passive datum guides; camera stand is separate.
base_x=100; base_y=64; base_z=4;
coupon_width=38; diam=3.5; clearance=0.6;
guide_wall=3; guide_height=3;
difference() {
  union() {
    translate([-base_x/2,-base_y/2,0]) cube([base_x,base_y,base_z]);
    for(side=[-1,1], x=[-36,16])
      translate([x,side*(coupon_width+clearance)/2-(side<0?guide_wall:0),base_z])
        cube([20,guide_wall,guide_height]);
  }
  for(x=[-42,42], y=[-26,26])
    translate([x,y,-0.1]) cylinder(h=base_z+0.2,d=diam,$fn=36);
}
// Target ROI x=[-10,10] along feed; y=[-(coupon_width+clearance)/2,
// -(coupon_width+clearance)/2+8] across the selected near edge.
// The open central span leaves room for illumination. Do not route the twist through these guides.
