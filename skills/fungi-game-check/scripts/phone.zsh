#!/bin/zsh
# phone: the signed build + install on Luke's iPhone (night-run/install-on-phone.sh), watched for the keychain stall.
#   zsh phone.zsh
# A macOS "codesign wants to access key" dialog has blocked unattended installs before. If one codesign process runs
# for FGC_STALL seconds (default 180) the dialog is almost certainly up: this stops the build and says so. Never waits forever.
# Total limit FGC_MAX seconds (default 2400). Result lines come from night-run/phone-install.log.
source ${0:A:h}/common.zsh
INSTALL=$NR/install-on-phone.sh; PLOG=$NR/phone-install.log
take_lock phone-install
START_LINE=$(( $(wc -l < "$PLOG" 2>/dev/null || echo 0) + 1 ))
zsh "$INSTALL" > "$LOGDIR/$STAMP-phone.stdout" 2>&1 &
JOB=$!
SEEN_PID=; SEEN_AT=0; T0=$SECONDS
stop_job() { pkill -P $JOB 2>/dev/null; pkill -x xcodebuild 2>/dev/null; kill $JOB 2>/dev/null; }
while kill -0 $JOB 2>/dev/null; do
  sleep 10
  CS=$(pgrep -x codesign | head -1)
  if [[ -n $CS && $CS == $SEEN_PID ]]; then
    if (( SECONDS - SEEN_AT >= ${FGC_STALL:-180} )); then
      stop_job
      echo "STALL keychain prompt: Luke must click Always Allow (enter the Mac password in the 'codesign wants to access key' dialog), then run phone again. The build was stopped; nothing was installed."
      exit 3
    fi
  elif [[ -n $CS ]]; then SEEN_PID=$CS; SEEN_AT=$SECONDS
  else SEEN_PID=; fi
  if (( SECONDS - T0 > ${FGC_MAX:-2400} )); then stop_job; echo "FAIL  phone install took over $(( ${FGC_MAX:-2400} / 60 )) min; stopped. Log: $PLOG"; exit 4; fi
done
wait $JOB; RC=$?
NEW=$(tail -n +$START_LINE "$PLOG" 2>/dev/null)
if [[ $NEW == *INSTALLED* ]]; then echo "PASS  installed on Luke's iPhone ($(echo "$NEW" | grep INSTALLED | tail -1))"; exit 0; fi
echo "FAIL  phone install (exit $RC): $(echo "$NEW" | grep -E 'FAILED|error:' | head -3 | cut -c1-240)"
echo "$NEW" | grep -qiE 'device.*(locked|not (found|connected|paired))|unlock' && echo "      the phone looks locked or unplugged: unlock it, keep it on cable or the same Wi-Fi, run again"
echo "      log: $PLOG"
exit 1
