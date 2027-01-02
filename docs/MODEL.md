# Persistence model

SimFS has strict, posix-weak, and adversarial sector/namespace behaviors. Every crash is a
combination of persisted file sizes, sector histories, and namespace changes. Strict exposes only
the live disk. Weak disks choose subsets; adversarial filler can make unpersisted sectors garbage.