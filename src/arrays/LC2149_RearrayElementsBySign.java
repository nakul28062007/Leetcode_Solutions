// Difficulty: Medium

package arrays;

public class LC2149_RearrayElementsBySign {
    class Solution {
        public int[] rearrangeArray(int[] nums) {
            int[] arr1 = new int[nums.length/2];
            int p1=0;
            int[] arr2 = new int[nums.length/2];
            int p2 =0;
            for(int i=0; i<nums.length; i++){
                if(nums[i]>=0 && p1<arr1.length){
                    arr1[p1] = nums[i];
                    p1++;
                }
                else if(nums[i]<0 && p2<arr2.length){
                    arr2[p2]=nums[i];
                    p2++;
                }
            }
            p1=p2=0;
            for(int i=0; i<nums.length; i++){
                if(i%2==0){
                    nums[i] = arr1[p1];
                    p1++;
                }
                else{
                    nums[i] = arr2[p2];
                    p2++;
                }
            }
            return nums;
        }
    }
    void main(){
        Solution obj = new Solution();
        int[] ans = obj.rearrangeArray(new int[]{3,1,-2,-5,2,-4});
        for(int val: ans) System.out.println(val);
    }
}
