# mapping_cart_bringup

台車に取り付けた Velodyne VLP-16 と MicroStrain 3DM-GX5-25 を使って、GLIM SLAM を起動するための bringup パッケージです。

このパッケージには起動用 launch と、台車固有の GLIM / MicroStrain 設定だけを置いています。`glim` や `glim_ros` の既存パッケージ本体は変更しません。

## 対象構成

- LiDAR: Velodyne VLP-16
- IMU: MicroStrain 3DM-GX5-25
- LiDAR 点群トピック: `/velodyne_points`
- IMU トピック: `/imu/data`
- LiDAR frame ID: `velodyne`
- IMU frame ID: `imu_link`
- GLIM base frame ID: `base_footprint`

## ビルド

ワークスペース直下で実行します。

```bash
colcon build --packages-select mapping_cart_bringup --symlink-install
source install/setup.bash
```

`glim` や `glim_ros` をまだビルドしていない場合は、先に依存パッケージも含めてビルドしてください。

```bash
colcon build --symlink-install
source install/setup.bash
```

## 起動

通常は以下で起動します。

```bash
ros2 launch mapping_cart_bringup vlp16_3dm_gx5_25_glim.launch.py
```

データ収集で保存先を明示する場合は、`dump_path` を指定して起動します。GLIMの地図データは、launchを終了したときにこのディレクトリへ保存されます。

```bash
ros2 launch mapping_cart_bringup vlp16_3dm_gx5_25_glim.launch.py \
  dump_path:=$HOME/glim_maps/$(date +%Y%m%d_%H%M%S)_vlp16_imu
```

この launch は以下のノードをまとめて起動します。

- `robot_state_publisher`
- `velodyne_driver_node`
- `velodyne_transform_node`
- `microstrain_inertial_driver_node`
- `glim_rosnode`

IMUを使わず、VLP-16だけでGLIMを起動する場合は以下を使います。

```bash
ros2 launch mapping_cart_bringup vlp16_glim.launch.py
```

VLP-16だけで保存先を明示する場合は以下です。

```bash
ros2 launch mapping_cart_bringup vlp16_glim.launch.py \
  dump_path:=$HOME/glim_maps/$(date +%Y%m%d_%H%M%S)_vlp16_only
```

この launch はMicroStrain driverを起動せず、GLIMのLiDAR単独CT odometry設定 `config/glim/vlp16_only` を使います。GLIM内部ではLiDARをセンサ姿勢として扱いますが、動的TFは `odom -> base_footprint` として出します。URDFの固定TFにより `base_footprint` から `velodyne` へつながるため、TFツリーはIMUありの場合と同じ親子構造になります。

## 起動引数

主な起動引数は以下です。

| 引数 | 既定値 | 説明 |
| --- | --- | --- |
| `lidar_device_ip` | `192.168.1.201` | VLP-16 のIPアドレス |
| `lidar_port` | `2368` | VLP-16 のUDPポート |
| `lidar_frame_id` | `velodyne` | LiDARのframe ID |
| `lidar_rpm` | `600.0` | VLP-16本体に設定した回転数。600rpmは10回転/秒です |
| `lidar_cut_angle` | `0.0` | scanを切る方位角 [rad]。GLIMでは固定角度境界のscanにするため、通常は `0.0` のまま使います。負の値にすると角度切り出しを無効化します |
| `lidar_gps_time` | `false` | VLP-16のGPS時刻を使うかどうか。GPS/PPS同期していない場合は `false` のままにします |
| `lidar_time_offset` | `0.0` | Velodyne driverが付けるLiDAR stampへの補正値 [s] |
| `lidar_timestamp_first_packet` | `true` | 1scanのstampを先頭パケット基準にするかどうか。GLIMで点群内の `time` フィールドを使うため、通常は `true` を使います |
| `imu_port` | `/dev/microstrain_main` | 3DM-GX5-25 のデバイスポート |
| `imu_baudrate` | `115200` | IMUの通信速度 |
| `imu_frame_id` | `imu_link` | IMUのframe ID |
| `imu_data_rate` | `100` | `/imu/data` の出力レート [Hz] |
| `glim_start_delay` | `5.0` | MicroStrainのactivate後にGLIMを起動するための待ち時間 [s] |
| `dump_path` | `/tmp/glim_vlp16_3dm_gx5_25` | GLIM終了時の保存先 |
| `record_bag` | `false` | `true` にすると、GLIMを動かしながら再実験用rosbagを保存します |
| `bag_path` | `/tmp/vlp16_imu_bag` | `record_bag:=true` のときのrosbag保存先 |
| `enable_octomap` | `false` | `true` にすると、GLIMのTFと `/velodyne_points` を使ってOctoMapと2D投影占有格子地図を作成し、launch終了時に `/projected_map` を保存します |
| `octomap_resolution` | `0.10` | OctoMapと2D投影地図の解像度 [m/cell]。細かくすると重くなります |
| `octomap_max_range` | `20.0` | OctoMapへ積む点群の最大距離 [m] |
| `octomap_occupancy_min_z` | `0.06` | 2D投影占有格子地図に使うoccupied voxelの最小高さ [m] |
| `octomap_occupancy_max_z` | `0.12` | 2D投影占有格子地図に使うoccupied voxelの最大高さ [m] |
| `projected_map_save_path` | `/tmp/glim_projected_map` | 保存するAMCL用地図のパス。拡張子なしで指定すると `.yaml` と画像が作成されます |
| `debug` | `false` | デバッグログ出力 |

例: LiDARのIPやIMUポートを指定して起動する場合。

```bash
ros2 launch mapping_cart_bringup vlp16_3dm_gx5_25_glim.launch.py \
  lidar_device_ip:=192.168.1.201 \
  imu_port:=/dev/microstrain_main
```

GLIMを動かしながら、あとで再実験するためのrosbagも同時に保存する場合は `record_bag:=true` を指定します。

```bash
mkdir -p $HOME/rosbags

ros2 launch mapping_cart_bringup vlp16_3dm_gx5_25_glim.launch.py \
  dump_path:=$HOME/glim_maps/$(date +%Y%m%d_%H%M%S)_vlp16_imu \
  record_bag:=true \
  bag_path:=$HOME/rosbags/$(date +%Y%m%d_%H%M%S)_vlp16_imu
```

このオプションで保存するtopicは `/velodyne_points`、`/imu/data`、`/tf_static` です。後でGLIMをやり直す入力として必要なセンサデータと固定TFだけを保存し、GLIMが出力する動的な `/tf` は記録しません。

GLIMで自己位置推定しながら、AMCL用の元データになる2D投影占有格子地図をリアルタイム確認したい場合は `enable_octomap:=true` を指定します。launchを止めるときに `map_saver_cli` が自動で起動し、`/projected_map` も保存されます。

```bash
ros2 launch mapping_cart_bringup vlp16_3dm_gx5_25_glim.launch.py \
  dump_path:=$HOME/glim_maps/$(date +%Y%m%d_%H%M%S)_vlp16_imu \
  enable_octomap:=true
```

AMCL用の `map.yaml` と画像の保存先を指定したい場合は、保存先ディレクトリを作ってから `projected_map_save_path` を指定します。

```bash
mkdir -p $HOME/maps

ros2 launch mapping_cart_bringup vlp16_3dm_gx5_25_glim.launch.py \
  dump_path:=$HOME/glim_maps/$(date +%Y%m%d_%H%M%S)_vlp16_imu \
  enable_octomap:=true \
  projected_map_save_path:=$HOME/maps/$(date +%Y%m%d_%H%M%S)_glim_projected_map
```

終了時保存には `nav2_map_server` の `map_saver_cli` を使います。未導入の場合は以下を追加してください。

```bash
sudo apt install ros-humble-nav2-map-server
```

RViz2ではFixed Frameを `map` にし、Map表示で `/projected_map` を選ぶと、`octomap_server` が作成している2D投影占有格子地図を確認できます。3D側を確認したい場合はMarkerArrayの `/occupied_cells_vis_array` も表示できます。

OctoMapはSLAMではなく、GLIMが出しているTFを使って `/velodyne_points` を地図座標へ積みます。2D SLAMのscan matchingやpose graphは動かないため、`slam_toolbox` よりは今回の用途に合います。ただし3D octreeを更新する分のCPU/メモリ負荷は増えます。重い場合は `octomap_resolution:=0.20`、`octomap_max_range:=10.0` のように粗く・短くしてください。

VLP-16本体のReturn ModeはSingle Return、通常はLast Returnに設定してください。この設定ではVLP-16のdata packet rateが約754 packets/sになり、ROS 2 Humbleの `velodyne_driver` が想定しているVLP16 packet rateと合います。600rpm、`lidar_cut_angle:=0.0` の組み合わせでは、固定方位角境界で切られた約10Hzの `/velodyne_points` になります。

Dual Returnではdata packet rateが約1508 packets/sになりますが、この `velodyne_driver` はVLP16のpacket rateをSingle Return相当として扱います。そのため、角度切り出しを無効化すると約20Hzの半回転相当scanになり、GLIMのscan matchingが不安定になりやすいです。Dual Returnで固定角度境界かつ10Hzにしたい場合は、driver本体ではなく別途packet再分割ノードが必要です。

`velodyne_driver` のROS 2版は `npackets` をパラメータとして宣言していないため、このbringupでは `lidar_npackets` 起動引数を使いません。1scanあたりのpacket数はdriver内部で `model` と `rpm` から計算されます。

## 設定ファイル

主な設定ファイルは以下です。

- `config/glim/vlp16_3dm_gx5_25/config_ros.json`
  - GLIMのROSトピック、frame ID、QoS、拡張モジュールを設定します。WSL2でも起動しやすいように、GLFW/OpenGLを使う `libstandard_viewer.so` は読み込まず、RViz用の `librviz_viewer.so` を使います。
- `config/glim/vlp16_3dm_gx5_25/config_sensors.json`
  - LiDAR-IMU外部パラメータ、IMUノイズ、PointCloud2フィールド名を設定します。
- `config/glim/vlp16_3dm_gx5_25/config_preprocess.json`
  - GLIMに渡す点群の前処理設定です。台車やLiDAR直下の床面など、センサ近傍に固定的に写り込む点をcropboxで除外します。WSL2/CPU環境で処理遅れを起こしにくいよう、遠距離しきい値と点群数も控えめにしています。
- Velodyneの点群変換は、GLIMに欠損点を含むorganized cloudを渡さないよう `organize_cloud=false` にしています。
- `config/glim/vlp16_3dm_gx5_25/config_odometry_cpu.json`
  - GPUを使わず、CPU版のGLIM odometry moduleを使う設定です。静止した台車から起動しやすいよう、初期化は `NAIVE` にし、下向きIMUの180度反転が加速度初期化の特異点にならないよう `init_T_world_imu` をX軸180度で明示しています。静止実測でgyro biasが十分小さいため `fix_imu_bias` も有効にしています。
- `config/glim/vlp16_only/`
  - IMUなしでVLP-16だけを使うGLIM設定です。odometry moduleはLiDAR単独の `libodometry_estimation_ct.so` を使い、local/global mappingのIMU factorは無効化しています。
- `config/microstrain/3dm_gx5_25.yml`
  - MicroStrain driver の上書き設定です。GLIMで使うIMU出力を中心に設定しています。GLIMでIMU時刻の巻き戻りを避けるため、`timestamp_source` はROS受信時刻を使う `0` にしています。
- `urdf/mapping_cart.urdf`
  - 台車の `base_footprint` から `imu_link`、`velodyne` への固定TFを定義します。実機の取り付け位置を測定して、このURDF内の `origin` を更新してください。

## マップの保存

GLIMの地図データは、`glim_rosnode` が終了するときに `dump_path` へ保存されます。保存するために別コマンドを実行する必要はありませんが、launchを強制終了せず、`Ctrl+C` で止めて保存完了を待ってください。

保存先を指定しない場合の既定値は以下です。

- IMUあり: `/tmp/glim_vlp16_3dm_gx5_25`
- VLP-16のみ: `/tmp/glim_vlp16_only`

`/tmp` は再起動や掃除で消えることがあるため、データ収集では `$HOME/glim_maps/...` のような永続ディレクトリを指定することを推奨します。

```bash
mkdir -p $HOME/glim_maps

ros2 launch mapping_cart_bringup vlp16_3dm_gx5_25_glim.launch.py \
  dump_path:=$HOME/glim_maps/$(date +%Y%m%d_%H%M%S)_vlp16_imu
```

収集を終えるときは、launchを起動した端末で `Ctrl+C` を1回押します。GLIMがlocal/global mappingの処理待ちを行ってから保存するため、数秒から数十秒かかることがあります。保存中に端末を閉じたり、再度 `Ctrl+C` を連打したりしないでください。

保存後、以下のようなファイルやディレクトリが `dump_path` 以下に作られます。

- `config.json` と各種 `config_*.json`: 収集時に使った設定
- `odom_imu.txt`, `odom_lidar.txt`: odometry結果の軌跡
- `traj_imu.txt`, `traj_lidar.txt`: global mapping結果の軌跡
- `submap_*`: GLIMのsubmapデータ

保存したdumpはoffline viewerで開けます。

```bash
ros2 run glim_ros offline_viewer
```

offline viewerを開いたら、`File` -> `Open Map` で保存した `dump_path` のディレクトリを選択します。点群ファイルとして持ち出したい場合は、offline viewer上で `File` -> `Save` -> `Export Points` を使ってPLY形式で出力します。

WSL2環境でoffline viewerが `glfw error 65543: GLX: Failed to create context` やSegmentation faultで起動できない場合は、GUIを使わない変換コマンドでdumpからPLYを書き出します。

```bash
ros2 run mapping_cart_bringup glim_dump_to_ply \
  $HOME/glim_maps/20260613_152154_vlp16_imu \
  $HOME/glim_maps/20260613_152154_vlp16_imu.ply
```

引数は `[GLIMのdumpディレクトリ] [出力PLYファイル]` です。出力したPLYはCloudCompare、MeshLab、Open3Dなどで確認できます。intensityを含めずXYZだけで出力したい場合は、末尾に `--no-intensity` を付けます。

```bash
ros2 run mapping_cart_bringup glim_dump_to_ply \
  $HOME/glim_maps/20260613_152154_vlp16_imu \
  $HOME/glim_maps/20260613_152154_vlp16_imu_xyz.ply \
  --no-intensity
```

RViz2で表示される `/glim_ros/map` は保存そのものとは別です。これはglobal mapをRViz表示するためのPointCloud2で、購読者がいるときだけ最大10秒に1回publishされます。重い処理なので、収集中は必要なときだけ表示し、普段は `/glim_ros/points` やTFを確認する運用を推奨します。

## rosbagでセンサデータを保存して再実験する

GLIMのパラメータ調整をあとで比較したい場合は、LiDAR点群、IMU、固定TFだけをrosbagに保存しておくと便利です。Velodyne packetからの再変換までは行わない前提なので、この保存launchでは `/velodyne_packets` は記録せず、GLIM入力に使う `/velodyne_points` を記録します。

GLIMを同時に動かさず、センサデータだけを軽く保存したい場合は保存専用launchも使えます。GLIMは起動せず、VLP-16 driver、Velodyne pointcloud変換、MicroStrain driver、robot state publisher、rosbag recordだけを起動します。

```bash
mkdir -p $HOME/rosbags

ros2 launch mapping_cart_bringup record_vlp16_3dm_gx5_25_bag.launch.py \
  bag_path:=$HOME/rosbags/$(date +%Y%m%d_%H%M%S)_vlp16_imu
```

このlaunchで保存するtopicは以下です。

- `/velodyne_points`
- `/imu/data`
- `/tf_static`

収集を終えるときは、launchを起動した端末で `Ctrl+C` を1回押します。保存したbagの中身は以下で確認できます。

```bash
ros2 bag info $HOME/rosbags/20260615_032200_vlp16_imu
```

保存したbagを使ってGLIMだけを再実行する場合は、bag再生専用launchを使います。実機driverは起動せず、bag playとGLIMだけを起動します。`dump_path` を変えれば、同じbagに対してGLIM設定を変えた結果を別ディレクトリへ保存できます。

```bash
ros2 launch mapping_cart_bringup replay_vlp16_3dm_gx5_25_bag_glim.launch.py \
  bag_path:=$HOME/rosbags/20260615_032200_vlp16_imu \
  dump_path:=$HOME/glim_maps/$(date +%Y%m%d_%H%M%S)_bag_replay
```

bag再生時にもOctoMapの2D投影占有格子地図を確認したい場合は、同じlaunchに `enable_octomap:=true` を付けます。

```bash
ros2 launch mapping_cart_bringup replay_vlp16_3dm_gx5_25_bag_glim.launch.py \
  bag_path:=$HOME/rosbags/20260615_032200_vlp16_imu \
  dump_path:=$HOME/glim_maps/$(date +%Y%m%d_%H%M%S)_bag_replay \
  enable_octomap:=true
```

bag再生で作った `/projected_map` も、launch終了時に自動保存できます。保存先を変えたい場合は `projected_map_save_path` を指定します。

```bash
mkdir -p $HOME/maps

ros2 launch mapping_cart_bringup replay_vlp16_3dm_gx5_25_bag_glim.launch.py \
  bag_path:=$HOME/rosbags/20260615_032200_vlp16_imu \
  dump_path:=$HOME/glim_maps/$(date +%Y%m%d_%H%M%S)_bag_replay \
  enable_octomap:=true \
  projected_map_save_path:=$HOME/maps/$(date +%Y%m%d_%H%M%S)_bag_projected_map
```

再生速度を落としてCPU負荷を下げたい場合は `bag_rate` を指定します。

```bash
ros2 launch mapping_cart_bringup replay_vlp16_3dm_gx5_25_bag_glim.launch.py \
  bag_path:=$HOME/rosbags/20260615_032200_vlp16_imu \
  bag_rate:=0.5 \
  dump_path:=$HOME/glim_maps/$(date +%Y%m%d_%H%M%S)_bag_replay_rate05
```

この再生launchでは、GLIMが読むtopic名は実機時と同じ `/velodyne_points` と `/imu/data` です。cropbox、`T_lidar_imu`、IMU時刻補正、odometry設定などを変更したら、再ビルドまたは設定ファイルの反映後に同じbagを再生して結果を比較してください。

### OctoMapから2D占有格子地図を確認・保存する

`enable_octomap:=true` のときは、`octomap_server` が `/velodyne_points` を `cloud_in` として購読し、GLIMのTFで `map` frameへ変換してOctoMapを更新します。2DロボットのAMCL用に確認する地図は `/projected_map` です。

```bash
ros2 topic list | grep -E 'projected_map|octomap|occupied_cells'
ros2 topic echo --once /projected_map/info
```

AMCL用の `map.yaml` と画像へ保存する場合は、`nav2_map_server` の `map_saver_cli` を使います。

```bash
mkdir -p $HOME/maps

ros2 run nav2_map_server map_saver_cli \
  -t /projected_map \
  -f $HOME/maps/glim_projected_map
```

launch終了時の自動保存を使う場合は、`Ctrl+C` を押す前にRViz2や `ros2 topic echo --once /projected_map/info` で `/projected_map` が更新されていることを確認してください。保存先ディレクトリは `map_saver_cli` 起動前に作っておく必要があります。

`/projected_map` は3D voxelを高さ方向に投影した地図です。2D LiDARロボットのAMCLで使う場合は、そのロボットが実際に見える障害物に近くなるよう、`octomap_occupancy_min_z` と `octomap_occupancy_max_z` を調整してください。床や台車が障害物として出すぎる場合は `octomap_occupancy_min_z` を上げ、机や棚を拾いたい場合は `octomap_occupancy_max_z` を上げます。

## LiDARとIMUの時刻同期

このbringupでは、まず安定して動かすためにIMUのstampはROS受信時刻を使っています。MicroStrainの `timestamp_source: 1` または `2` はデバイス時刻ベースで高精度ですが、GPS時刻が確立する前後で時刻ジャンプが起きるとGLIMがIMUを破棄することがあります。

VLP-16側は、点群のscan stampを先頭パケット基準にするため `lidar_timestamp_first_packet:=true` を既定にしています。`/velodyne_points` には `time` フィールドが入り、GLIM側は `config_sensors.json` の `autoconf_perpoint_times` で点ごとの相対時刻を使います。

現在の設定では、Velodyneの点ごとの相対時刻を明示的に使い、`perpoint_time_scale` を `0.98` にしています。これは、VLP-16の点群末尾時刻が次フレームstampを約1msだけ越えて `imu_rate stamp does not cover the scan duration range!!` が出る場合に、scan durationを少しだけ短く見積もるためです。

ソフトウェアだけで調整する場合は、まず `config/glim/vlp16_3dm_gx5_25/config_ros.json` の以下を小さく調整します。

```json
"imu_time_offset": 0.002,
"points_time_offset": 0.0
```

単位は秒です。IMUを遅らせたい場合は `imu_time_offset` を正、LiDAR点群を遅らせたい場合は `points_time_offset` を正にします。現在は、GLIMの `imu_rate stamp does not cover the scan duration range!!` が約1msだけ出る環境に合わせて、IMU stampを2msだけ後ろへ補正しています。目安として、まず `0.001` から `0.005` 程度で変えて、警告や急旋回時の地図の二重化・歪みが減る方向を探します。

Velodyne driver側のstampだけを補正したい場合は、launch引数で `lidar_time_offset` を指定できます。

```bash
ros2 launch mapping_cart_bringup vlp16_3dm_gx5_25_glim.launch.py \
  lidar_time_offset:=0.005
```

より正確に同期するには、VLP-16と3DM-GX5-25の両方へ同じPPS/GPS時刻源を入れます。その場合はVelodyne側でGPS/PPS時刻が有効になってから `lidar_gps_time:=true` を検討し、MicroStrain側もデバイス時刻ベースの `timestamp_source` を使えるか確認します。GPS時刻が不安定な状態で有効化すると、時刻ジャンプでGLIMが不安定になるため注意してください。

## 取り付けオフセット

台車基準の取り付け位置は、以下のURDFで設定します。

```text
urdf/mapping_cart.urdf
```

TFツリーは以下の形です。

```text
map -> odom -> base_footprint -> base_link -> imu_link
                                       \-> velodyne
```

現在のURDFでは、台車基準とIMU、LiDARの固定ジョイントを次のように置いています。実機の取り付けを変更した場合は、実測した値へ置き換えてください。

```xml
<joint name="base_footprint_to_base_link" type="fixed">
  <origin xyz="0 0 0.13" rpy="0 0 0" />
</joint>

<joint name="base_link_to_imu_link" type="fixed">
  <origin xyz="0.10 -0.025 0.0" rpy="3.141592653589793 0 0" />
</joint>

<joint name="base_link_to_velodyne" type="fixed">
  <origin xyz="0.16 0.01 0.04" rpy="0 0 0" />
</joint>
```

`xyz` の単位はメートル、`rpy` の単位はラジアンです。`base_footprint` は床面上の台車基準点として扱い、xを前方、yを左、zを上に取ります。現在の設定では、VLP-16は `base_link` 原点から前方に0.16m、y正方向に0.01m、上方に0.04mの位置にあります。

GLIM内部で使うLiDAR-IMU外部パラメータは、以下の `T_lidar_imu` でも設定します。URDFのTFと矛盾しないように、URDFを更新したらこの値も同じ相対姿勢に合わせてください。

LiDARとIMUの取り付け位置・姿勢は、以下の `T_lidar_imu` で設定します。

```text
config/glim/vlp16_3dm_gx5_25/config_sensors.json
```

現在の初期値は以下です。

```json
"T_lidar_imu": [
  -0.06,
  -0.035,
  -0.04,
  1.0,
  0.0,
  0.0,
  0.0
]
```

`T_lidar_imu` は、IMU座標系の点をLiDAR座標系へ変換する姿勢です。

```text
p_lidar = T_lidar_imu * p_imu
```

配列の形式は以下です。

```text
[x, y, z, qx, qy, qz, qw]
```

- `x, y, z`: IMU原点から見たLiDAR座標系での並進成分 [m]
- `qx, qy, qz, qw`: IMU座標系からLiDAR座標系への回転を表すクォータニオン

初期値は並進ゼロ・回転なしです。実機でSLAMを安定させるには、台車上でのVLP-16と3DM-GX5-25の相対位置・相対姿勢を測定し、この値を更新してください。

VLP-16を台車に低く取り付けているため、台車本体やLiDAR直下の床面が点群に入りやすくなります。これらは環境地図として使うべきではないので、GLIMの前処理でLiDAR近傍の箱領域を除外しています。

```json
"enable_cropbox_filter": true,
"crop_bbox_frame": "lidar",
"crop_bbox_min": [-0.4, -0.35, -0.3],
"crop_bbox_max": [0.5, 0.35, 0.2]
```

このboxはLiDAR座標系で、box内部の点を捨てます。台車の一部がまだ写る場合はboxを広げ、近くの壁や対象物まで消えすぎる場合はboxを狭めてください。床全体は環境の安定した特徴として使える場合があるため、まずはLiDAR直下と台車本体の写り込みだけを消す方針にしています。

## 起動前の確認

VLP-16のIPアドレスとPC側ネットワーク設定が同じセグメントにあることを確認してください。既定ではVLP-16を `192.168.1.201` として扱います。

## WSL2でUSB IMUを使う場合

WSL2上のROS 2からUSB接続の3DM-GX5-25を使う場合は、Windows側で `usbipd` を使ってUSBデバイスをWSL2へアタッチします。VLP-16はEthernet接続なので、この手順の対象は主にMicroStrain IMUです。

### Windows側でデバイスを確認

Windows PowerShellを管理者権限で開き、USBデバイス一覧を確認します。

```powershell
usbipd list
```

MicroStrain IMUに対応する `BUSID` を確認します。表示例では `2-3` のような値です。

### 初回だけbindする

対象デバイスをWSL2へ共有できるようにします。この操作は通常、対象デバイスごとに初回だけ必要です。

```powershell
usbipd bind --busid <BUSID>
```

例:

```powershell
usbipd bind --busid 2-3 --force
```

### WSL2へattachする

ROS 2を動かすWSL2ディストリビューションへUSBデバイスを接続します。

```powershell
usbipd attach --wsl --busid <BUSID>
```

例:

```powershell
usbipd attach --wsl --busid 2-3
```

複数のWSL2ディストリビューションがある場合は、ディストリビューション名を指定できます。

```powershell
usbipd attach --wsl Ubuntu-22.04 --busid 2-3
```

### WSL2側で認識を確認

WSL2のターミナルで、USBデバイスとシリアルデバイスが見えているか確認します。

```bash
lsusb
ls /dev/ttyACM* /dev/ttyUSB*
```

udevリンク `/dev/microstrain_main` が使えない場合や、3DM-GX5-25が別のシリアルデバイスに割り当てられた場合は、launch引数で指定します。

```bash
ros2 launch mapping_cart_bringup vlp16_3dm_gx5_25_glim.launch.py \
  imu_port:=/dev/ttyACM1
```

権限エラーでIMUを開けない場合は、現在のユーザーがシリアルデバイスを読めるか確認してください。一時的な確認としては以下を使えます。

```bash
sudo chmod a+rw /dev/ttyACM0
```

恒久的には `dialout` グループへの追加やudevルールで対応します。

```bash
sudo usermod -aG dialout $USER
```

グループ追加後は、WSL2を開き直してから確認してください。

### 取り外す場合

使用後にWindows側へ戻す場合は、PowerShellでdetachします。

```powershell
usbipd detach --busid <BUSID>
```

例:

```powershell
usbipd detach --busid 2-3
```

IMUのデバイスポートは環境によって変わることがあります。必要に応じて確認します。

```bash
ls /dev/ttyACM* /dev/ttyUSB*
```

データが出ているか確認する例です。

```bash
ros2 topic hz /velodyne_points
ros2 topic hz /imu/data
```

`Velodyne poll() timeout` が出る場合は、GLIM本体ではなくVLP-16からUDPパケットを受信できていない状態です。LiDARの電源、LANケーブル、PC側IPアドレス、`lidar_device_ip`、`lidar_port` を確認してください。

静止した室内でVLP-16のみのGLIMでもTFが大きく暴れる場合は、まずscan分割を確認してください。VLP-16はSingle Return、600rpm、`lidar_cut_angle:=0.0` で使うことを推奨します。この組み合わせでは、VLP-16本体の1回転に対応するscanが方位角0rad付近で切られ、`/velodyne_points` は約10Hzになります。角度切り出しを無効化したい場合は `lidar_cut_angle:=-1.0` を指定できますが、packet数基準のscanになり境界角度が安定しにくくなります。

正常な目安として、静止環境では `tf2_echo odom base_footprint` のroll/pitch/yawが数十度単位で飛ばず、位置も数m単位で跳ねない状態になります。実機確認では、VLP-16本体をSingle Returnにし、`lidar_cut_angle:=0.0` を使うことで `/velodyne_points` が約10Hzになりました。この状態が現在の推奨設定です。

Dual ReturnではVLP-16のdata packet rateがSingle Returnの約2倍になります。ROS 2 Humbleの `velodyne_driver` はVLP16の内部packet rateをSingle Return相当で扱うため、Dual Returnで `lidar_cut_angle:=-1.0` を使うと約20Hzの半回転相当scanになり、固定角度境界の1回転scanになりません。GLIMで安定して地図を作る用途では、Dual ReturnではなくSingle Returnを使ってください。

VLP-16へpingが通るのに `/velodyne_packets` や `/velodyne_points` が出ない場合は、LiDARのUDP送信先IPがPC側IPと一致していない可能性があります。VLP-16のWeb設定画面で送信先IPをPCのLiDAR用インターフェースに合わせるか、PC側IPをLiDARの送信先設定に合わせてください。この環境ではPC側のLiDAR用IPは `192.168.1.1` です。

UDPパケットが届いているかを直接見る場合は、LiDAR用インターフェース名を確認してから `tcpdump` を使います。権限が必要なので、通常は `sudo` を付けます。

```bash
ip -br addr
sudo tcpdump -ni eth1 udp port 2368
```

`IMU timestamp rewind detected!!` が出る場合は、IMUメッセージの時刻が単調増加していません。このbringup設定ではMicroStrain driverの `timestamp_source` を `0` にして、ROS受信時刻でstampするようにしています。

`glfw error 65543: GLX: Failed to create context` が出る場合は、OpenGL/GLFWのビューアがWSL2の描画環境で起動できていない状態です。このbringup設定では `libstandard_viewer.so` を無効化し、RViz用出力だけを使うようにしています。地図やTFを確認する場合は別ターミナルでRViz2を起動してください。

`large time difference between points and imu!!`、`insufficient number of IMU data between LiDAR scans!!`、`IMU prediction is not good` が続く場合は、LiDARとIMUの時刻差、GLIM処理遅れ、LiDAR-IMU外部パラメータのいずれかが疑わしい状態です。このbringupでは点群数を抑え、WSL2/CPU環境でも処理遅れを起こしにくい設定にしています。IMUサンプル数を増やしたい場合は、実機で安定することを確認しながら `imu_data_rate:=200` を試してください。

GLIMの処理が追いつかない状態でIMU QoS depthを大きくしすぎると、古いIMUサンプルがキューに溜まり、`large time difference between points and imu!!` が増えることがあります。このbringupでは古いIMUを溜め込みすぎず、LiDAR scan間のIMUサンプル不足も起こしにくいよう、IMU QoS depthを `200` にしています。

## 注意

`T_lidar_imu` が実際の取り付けと大きく異なると、初期化や地図生成が不安定になることがあります。まずはセンサ時刻、トピック出力、frame IDを確認し、その後に取り付けオフセットを調整してください。

## Velodyneの点群の更新レートが遅いとき

``` bash
ros2 topic hz /velodyne_points
```

で調べたところ、1-2Hzしか出ていない場合は、UDP受信やROS 2 middlewareの取りこぼしを疑います。VLP-16をSingle Return、600rpm、`lidar_cut_angle:=0.0` で使っている場合、正常な `/velodyne_points` は約10Hzです。


## UbuntuのUDP受信バッファを拡張する

``` bash
sudo sysctl -w net.core.rmem_max=26214400
sudo sysctl -w net.core.rmem_default=26214400
```

これによって、1-2Hzしか出ていなかった `/velodyne_points` topicが2-4Hzに改善することがあります。
ただ、これだけだと改善幅が小さいので、実際は以下も入れる必要があります。

## RMWをCycloneDDSに入れ替える
ROS2デフォルトの通信エンジンはWSLと相性が悪いようで、CycloneDDSにすることで劇的に改善しました。

``` bash
sudo apt install ros-${ROS_DISTRO}-rmw-cyclonedds-cpp
export RMW_IMPLEMENTATION=rmw_cyclonedds_cpp
```

