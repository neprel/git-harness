"""Private-fixture state/process/listener snapshots; never store credential bytes."""
import hashlib
import os
import stat
from pathlib import Path


def control_state(root):
    files = {}
    for path in sorted(root.rglob('*')):
        info = path.lstat()
        item = {'mode':info.st_mode,'size':info.st_size,'inode':info.st_ino,'mtime_ns':info.st_mtime_ns}
        if stat.S_ISREG(info.st_mode):
            if path.suffix == '.key' or 'credential' in path.name.lower():
                item['content_not_read'] = 'credential/key file: metadata only'
            else:
                descriptor = os.open(path, os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK)
                try:
                    current=os.fstat(descriptor)
                    assert stat.S_ISREG(current.st_mode) and current.st_size < 4*1024**2
                    digest=hashlib.sha256()
                    while chunk := os.read(descriptor,65536):digest.update(chunk)
                    item['sha256']=digest.hexdigest()
                finally:os.close(descriptor)
        elif stat.S_ISLNK(info.st_mode):item['symlink']=os.readlink(path)
        files[str(path.relative_to(root))]=item
    processes={}
    for path in Path('/proc').iterdir():
        if not path.name.isdigit():continue
        try:
            value=(path/'stat').read_text().rsplit(')',1)[1].split()
            processes[path.name+':'+value[19]]={'pid':int(path.name),'ppid':int(value[1]),'start_ticks':value[19],'exe':os.readlink(path/'exe'),'argv':(path/'cmdline').read_bytes().decode().split('\0')}
        except (OSError,ValueError):continue
    listeners=[]
    for protocol in ['unix','tcp','tcp6']:
        for line in (Path('/proc/net')/protocol).read_text().splitlines()[1:]:
            fields=line.split()
            if (protocol=='unix' and fields[3]=='00010000') or (protocol!='unix' and fields[3]=='0A'):
                listeners.append(protocol+':'+line.strip())
    return {'files':files,'processes':processes,'listeners':sorted(listeners)}


def control_difference(before,after):
    return {
        'changed_paths':sorted(path for path in before['files'].keys()|after['files'].keys() if before['files'].get(path)!=after['files'].get(path)),
        'new_live_processes': [after['processes'][key] for key in sorted(after['processes'].keys()-before['processes'].keys())],
        'new_listeners':sorted(set(after['listeners'])-set(before['listeners'])),
        'removed_listeners':sorted(set(before['listeners'])-set(after['listeners'])),
    }
