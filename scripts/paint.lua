-- Aseprite batch only. Draw a new layered sprite from inert JSON and a GPL palette.
-- No open sprite is read or modified. All coordinates are in texture pixels.
local function path(key)
  local value=app.params[key]
  assert(value and value~="", "Missing --script-param "..key.."=...")
  return value
end
local function read(file)
  local f=assert(io.open(file,"rb"))
  local raw=f:read("*a")
  f:close()
  return raw
end
local function integer(n,lo,hi)
  assert(type(n)=="number" and n%1==0 and n>=lo and n<=hi,"Invalid integer "..tostring(n))
  return n
end
local function draw()
  local name=path("out")
  local src,png=name..".aseprite",name..".png"
  for _,p in ipairs({src,png}) do
    assert(not app.fs.isFile(p) and not app.fs.isDirectory(p),"Output already exists: "..p)
  end
  local data=json.decode(read(path("input")))
  local w,h=integer(data.width,1,4096),integer(data.height,1,4096)
  local ramps={}
  for line in read(path("palette")):gmatch("[^\r\n]+") do
    local r,g,b,key,index=line:match("^%s*(%d+)%s+(%d+)%s+(%d+)%s+([%w_-]+)%.([1-9])%s*$")
    if key then
      ramps[key]=ramps[key] or {}
      local ramp=ramps[key]
      index=tonumber(index)
      assert(ramp[index]==nil,"Duplicate colour: "..key.."."..index)
      ramp[index]=app.pixelColor.rgba(integer(tonumber(r),0,255),
        integer(tonumber(g),0,255),integer(tonumber(b),0,255),255)
    end
  end
  -- Older Aseprite versions expose JSON arrays as indexable userdata.
  assert(data.layers and #data.layers>0,"No layers")
  local s=Sprite(w,h,ColorMode.RGB)
  for i,part in ipairs(data.layers) do
    local layer=i==1 and s.layers[1] or s:newLayer()
    assert(type(part.name)=="string" and #part.name>0,"Missing layer name")
    layer.name=part.name
    local img=(layer:cel(1) or s:newCel(layer,1)).image
    assert(part.stamps and #part.stamps>0,"No stamps")
    for _,stamp in ipairs(part.stamps) do
      local key=stamp.ramp
      local ramp=assert(ramps[key],"Unknown ramp: "..tostring(key))
      local x,y=integer(stamp.x,0,w-1),integer(stamp.y,0,h-1)
      local rows=stamp.rows
      assert(rows and #rows>0 and type(rows[1])=="string","Missing rows")
      local width=#rows[1]
      assert(width>0 and x+width<=w and y+#rows<=h,"Stamp outside atlas: "..key)
      for j,row in ipairs(rows) do
        assert(type(row)=="string" and #row==width and row:match("^%d+$"),"Invalid row: "..j)
        for k=1,width do
          local n=tonumber(row:sub(k,k))
          if n~=0 then
            local color=assert(ramp[n],"Unknown colour: "..key.."."..n)
            img:drawPixel(x+k-1,y+j-1,color)
          end
        end
      end
    end
  end
  s:saveAs(src)
  s:saveCopyAs(png)
  assert(app.fs.isFile(src) and app.fs.isFile(png),"Check output directory")
  print("PAINT_OK",w,h,#s.layers)
  s:close()
end
assert(not app.isUIAvailable,"Use Aseprite -b to keep the active document untouched")
draw()
