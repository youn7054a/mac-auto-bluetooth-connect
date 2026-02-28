local speakerMAC = "7c-96-d2-db-bb-bb"  -- 본인 MAC 주소로 변경

usbWatcher = hs.usb.watcher.new(function(data)
    if data.productName == "USB audio CODEC" then
        if data.eventType == "added" then
            hs.timer.doAfter(2, function()
                hs.task.new("/opt/homebrew/bin/blueutil", function(exitCode, stdOut, stdErr)
                    hs.alert.show("블루투스 스피커 연결됨")
                end, {"--connect", speakerMAC}):start()
            end)
        elseif data.eventType == "removed" then
            hs.task.new("/opt/homebrew/bin/blueutil", function(exitCode, stdOut, stdErr)
                hs.alert.show("블루투스 스피커 연결 해제")
            end, {"--disconnect", speakerMAC}):start()
        end
    end
end)
usbWatcher:start()
