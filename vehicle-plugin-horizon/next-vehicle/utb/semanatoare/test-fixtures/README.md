# Lightweight isolated tests, not Paper

The fake Bukkit and JUnit classes in `fake-bukkit` are tiny test doubles used
only in an explicitly isolated compilation. They MUST NOT be packaged with the
plugin or included in any source set. They do not establish compatibility with
the actual Paper API or with protection plugins. `SeederTransactionSmoke`
checks a few acceptance/rollback/consumption paths; the regular JUnit tests
remain in the plugin test tree and must run under the normal Gradle build.

Example (Java 21 and an Eclipse compiler jar supplied externally):

```
java -jar /path/to/ecj.jar -21 -d /tmp/seeder-tests \
 $(find test-fixtures/fake-bukkit -name '*.java') \
 ../../../paper-plugin/src/main/java/com/mrcrayfish/vehicle/paper/runtime/{DiscHarrowWorkPath,SeederHitchKinematics,SeederPlantingRules,SeederPlantingWork,SeederWorkController}.java \
 ../../../paper-plugin/src/test/java/com/mrcrayfish/vehicle/paper/runtime/Seeder{HitchKinematics,PlantingRules}Test.java
java -cp /tmp/seeder-tests com.mrcrayfish.vehicle.paper.runtime.SeederTestsMain
java -cp /tmp/seeder-tests com.mrcrayfish.vehicle.paper.runtime.SeederTransactionSmoke
```
Paths in this example are relative to the `semanatoare` directory; adjust the
path to `paper-plugin` for your workspace layout.
